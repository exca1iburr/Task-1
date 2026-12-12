const PROMPTS = [
  "Hi!",
  "Who are you?",
  "What can you do?",
  "What time is it?",
  "What's today's date?",
  "Tell me a joke",
  "What's the weather?",
  "Bye",
];

export default function SuggestedPrompts({ onSelect, disabled }) {
  return (
    <section className="suggested-prompts" aria-label="Suggested prompts">
      <span className="prompts-label">Try asking:</span>
      <div className="prompts-list">
        {PROMPTS.map((prompt) => (
          <button
            key={prompt}
            type="button"
            className="prompt-chip"
            onClick={() => onSelect(prompt)}
            disabled={disabled}
          >
            {prompt}
          </button>
        ))}
      </div>
    </section>
  );
}
