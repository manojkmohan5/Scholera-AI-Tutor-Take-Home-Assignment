import { useState } from "react";
import axios from "axios";
import Message from "./Message";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";
const starterPrompt = "How does Week 3 connect to what we learned in Week 9?";

function Chat({ uploadedFiles }) {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Ask about any uploaded lecture topic. I answer from indexed material only and show which source lectures were used.",
      sources: [],
    },
  ]);
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);

  const askQuestion = async () => {
    const trimmedQuestion = question.trim();
    if (!trimmedQuestion || isLoading) {
      return;
    }

    setMessages((current) => [...current, { role: "user", content: trimmedQuestion }]);
    setQuestion("");
    setIsLoading(true);

    try {
      const response = await axios.post(`${API_BASE_URL}/ask`, { question: trimmedQuestion });
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: response.data.answer,
          sources: response.data.sources || [],
        },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content:
            error.response?.data?.detail ||
            "I couldn't answer that yet. Make sure the backend is running and course files are indexed.",
          sources: [],
        },
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <section className="spotify-panel flex min-h-[42rem] flex-col rounded-[1.75rem] p-6 text-white">
      <div className="mb-6 flex items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-silver">Now Playing</p>
          <h2 className="mt-2 font-display text-3xl font-semibold">Ask across documents</h2>
        </div>
        <button
          type="button"
          onClick={() => setQuestion(starterPrompt)}
          className="rounded-full border border-white/10 bg-white/5 px-4 py-2 text-sm font-medium text-white transition hover:border-white/20 hover:bg-white/10"
        >
          Load demo prompt
        </button>
      </div>

      <div className="mb-4 rounded-2xl border border-white/8 bg-[#181818] px-4 py-3 text-sm text-silver">
        {uploadedFiles.length
          ? `${uploadedFiles.length} indexed document(s) available for retrieval.`
          : "Upload and index lecture PDFs first. Questions without indexed material will fail safely."}
      </div>

      <div className="spotify-scroll flex-1 space-y-4 overflow-y-auto pr-1">
        {messages.map((message, index) => (
          <Message
            key={`${message.role}-${index}`}
            role={message.role}
            content={message.content}
            sources={message.sources}
          />
        ))}
      </div>

      <div className="mt-6 rounded-[1.5rem] border border-white/8 bg-[#181818] p-3">
        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Ask about summaries, relationships, differences, or chapter-level concepts..."
          className="min-h-28 w-full resize-none border-0 bg-transparent p-2 text-sm text-white outline-none placeholder:text-silver"
        />
        <div className="flex items-center justify-between gap-3 px-2 pb-2">
          <p className="text-xs text-silver">Grounded answers only. Unsupported questions return “I don't know”.</p>
          <button
            type="button"
            onClick={askQuestion}
            disabled={!question.trim() || isLoading}
            className="rounded-full bg-aurora px-5 py-2 text-sm font-semibold text-black transition hover:bg-auroraSoft disabled:cursor-not-allowed disabled:bg-[#3f3f3f] disabled:text-silver"
          >
            {isLoading ? "Thinking..." : "Send"}
          </button>
        </div>
      </div>
    </section>
  );
}

export default Chat;
