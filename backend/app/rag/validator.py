from __future__ import annotations

import re


FALLBACK_MESSAGE = "I don't have enough information in the uploaded documents."


def _normalize_tokens(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9]{4,}", text.lower())
        if token not in {"that", "this", "with", "from", "have", "your", "about"}
    }


def validate_answer(answer: str, chunks: list[dict]) -> str:
    if not answer:
        return FALLBACK_MESSAGE

    lowered = answer.lower().strip()
    
    # Catch obvious garbage repetition (like "E E E E")
    if len(lowered) > 10 and len(set(lowered.replace(" ", ""))) < 3:
        return FALLBACK_MESSAGE

    if "i don't know" in lowered or "i do not know" in lowered or "enough information" in lowered:
        return "I don't have enough information in the course materials to answer that."

    context_text = " ".join(chunk["text"] for chunk in chunks)
    context_tokens = _normalize_tokens(context_text)

    # Filter out empty or very short sentences before validating
    answer_sentences = [s.strip() for s in re.split(r"[.!?]\s+", answer) if len(s.strip()) > 10]
    if not answer_sentences:
        # If the answer was just very short but not "I don't know", check if it's grounded
        single_tokens = _normalize_tokens(answer)
        if single_tokens and len(single_tokens & context_tokens) / len(single_tokens) >= 0.5:
            return answer
        return FALLBACK_MESSAGE

    supported_sentences = 0
    for sentence in answer_sentences:
        sentence_tokens = _normalize_tokens(sentence)
        if not sentence_tokens:
            # If a sentence has no long tokens, we check if it's purely generic
            # For now, we'll be cautious
            continue
            
        overlap_ratio = len(sentence_tokens & context_tokens) / max(len(sentence_tokens), 1)
        # Require at least 25% overlap for a sentence to be considered grounded
        if overlap_ratio >= 0.25:
            supported_sentences += 1

    # Require at least 50% of sentences to be grounded
    if supported_sentences / len(answer_sentences) < 0.5:
        return FALLBACK_MESSAGE

    return answer

