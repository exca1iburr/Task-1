export default function ChatHeader({ onReset, isLoading }) {
  return (
    <header className="chat-header">
      <div className="chat-header-main">
        <div>
          <div className="chat-title-row">
            <h1>Rule-Based Chatbot</h1>
            <span className="engine-badge">Predefined Rules</span>
          </div>
          <p className="rule-notice">
            Pattern-matching assistant (regex + JSON templates) — not generative AI.
          </p>
        </div>
        <button
          type="button"
          className="reset-btn"
          onClick={onReset}
          disabled={isLoading}
          title="Clear chat history and reset session context"
        >
          Reset chat
        </button>
      </div>
    </header>
  );
}
