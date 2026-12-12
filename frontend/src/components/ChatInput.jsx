export default function ChatInput({ value, onChange, onSubmit, isLoading, maxLength }) {
  const trimmedLength = value.trim().length;
  const canSend = !isLoading && trimmedLength > 0 && trimmedLength <= maxLength;

  const handleSubmit = (event) => {
    event.preventDefault();
    if (canSend) {
      onSubmit(value);
    }
  };

  return (
    <form className="chat-input-form" onSubmit={handleSubmit}>
      <input
        type="text"
        className="chat-text-input"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Type a message and press Enter..."
        maxLength={maxLength}
        disabled={isLoading}
        aria-label="Chat message"
      />
      <button type="submit" className="send-btn" disabled={!canSend}>
        {isLoading ? "Sending..." : "Send"}
      </button>
    </form>
  );
}
