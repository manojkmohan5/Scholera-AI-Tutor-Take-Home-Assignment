function Message({ role, content, sources = [] }) {
  const isUser = role === "user";

  return (
    <article
      className={`rounded-[1.5rem] px-5 py-4 ${
        isUser
          ? "ml-auto max-w-[85%] bg-aurora text-black"
          : "mr-auto max-w-[92%] border border-white/6 bg-[#1b1b1b] text-white"
      }`}
    >
      <p className="mb-2 text-xs font-semibold uppercase tracking-[0.25em] opacity-70">
        {isUser ? "Question" : "Assistant"}
      </p>
      <p className="whitespace-pre-wrap text-sm leading-7">{content}</p>

      {!isUser && sources.length ? (
        <div className="mt-4 flex flex-wrap gap-2">
          {sources.map((source) => (
            <span
              key={source}
              className="rounded-full bg-white/6 px-3 py-1 text-xs font-medium uppercase tracking-[0.15em] text-aurora"
            >
              {source}
            </span>
          ))}
        </div>
      ) : null}
    </article>
  );
}

export default Message;
