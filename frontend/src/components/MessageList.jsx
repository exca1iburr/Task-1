import { useEffect, useRef } from "react";

export default function MessageList({ messages, isLoading }) {
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  return (
    <div className="message-list" role="log" aria-live="polite">
      {messages.map((msg) => (
        <div
          key={msg.id}
          className={`message-row ${msg.sender === "user" ? "message-row-user" : "message-row-bot"}`}
        >
          <div className={`message-bubble ${msg.sender === "user" ? "bubble-user" : "bubble-bot"}`}>
            <div className="message-meta">
              <span className="sender-label">{msg.sender === "user" ? "You" : "Bot"}</span>
              {msg.sender === "bot" && msg.intent && (
                <span className="intent-tag">intent: {msg.intent}</span>
              )}
            </div>
            <p className="message-text">{msg.text}</p>
          </div>
        </div>
      ))}

      {isLoading && (
        <div className="message-row message-row-bot">
          <div className="message-bubble bubble-bot bubble-loading">
            <div className="message-meta">
              <span className="sender-label">Bot</span>
            </div>
            <p className="message-text">Matching predefined rules...</p>
          </div>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  );
}
