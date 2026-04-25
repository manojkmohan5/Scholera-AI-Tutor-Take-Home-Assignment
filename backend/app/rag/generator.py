from __future__ import annotations

import re
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from app.rag.settings import GENERATOR_MODEL_ID, get_torch_dtype


_tokenizer = None
_model = None


def _get_model_bundle():
    global _tokenizer, _model

    if _tokenizer is None:
        _tokenizer = AutoTokenizer.from_pretrained(GENERATOR_MODEL_ID, trust_remote_code=True)

    if _model is None:
        model_kwargs = {
            "dtype": get_torch_dtype(),
            "device_map": "auto" if torch.cuda.is_available() else None,
            "low_cpu_mem_usage": True,
            "trust_remote_code": True,
        }
        _model = AutoModelForCausalLM.from_pretrained(GENERATOR_MODEL_ID, **model_kwargs)

    return _tokenizer, _model


def _format_context(chunks: list[dict]) -> str:
    # Use only the text content to keep the prompt clean for the small model
    return "\n\n".join(chunk["text"] for chunk in chunks)


def _clean_text(text: str) -> str:
    # Remove non-printable characters and excessive whitespace
    text = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def generate_answer(question: str, chunks: list[dict]) -> str:
    if not chunks:
        return "I don't have enough information in the course materials to answer that."

    tokenizer, model = _get_model_bundle()
    model.eval()
    
    context = _format_context(chunks)
    context = _clean_text(context)
    
    # Truncate context to ensure the question and system prompt fit in the context window
    # TinyLlama has a 2048 token window. We reserve 300 for generation and ~200 for prompt framing.
    context_token_ids = tokenizer.encode(context, add_special_tokens=False)
    max_context_tokens = 4000
    if len(context_token_ids) > max_context_tokens:
        context = tokenizer.decode(context_token_ids[:max_context_tokens], skip_special_tokens=True)
        context += "\n...[Context truncated]"

    system_message = (
        "You are a highly intelligent academic AI Tutor. Your goal is to explain concepts clearly "
        "using ONLY the provided excerpts. Do not use outside knowledge. "
        "If the exact answer to the user's question is not stated in the excerpts, "
        "you MUST reply exactly with: \"I don't have enough information in the course materials to answer that.\"\n"
        "Otherwise, start with a direct answer and be concise."
    )
    user_message = f"COURSE EXCERPTS:\n{context}\n\nQUESTION: {question}"
    
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": user_message}
    ]
    
    if getattr(tokenizer, "chat_template", None):
        prompt_text = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    else:
        prompt_text = f"System: {system_message}\nUser: {user_message}\nAssistant:"

    inputs = tokenizer(prompt_text, return_tensors="pt").to(model.device)

    with torch.no_grad():
        generated_ids = model.generate(
            **inputs,
            max_new_tokens=300,
            do_sample=False,
        )
    
    new_tokens = generated_ids[0][inputs["input_ids"].shape[-1] :]
    answer = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
    
    # Clean up any leftover prompt markers
    answer = re.sub(r"^(Assistant|Answer|Response|Helpful Answer):", "", answer, flags=re.IGNORECASE).strip()
    
    if not answer or len(answer) < 5:
        return "I don't have enough information in the course materials to answer that."
        
    return answer
