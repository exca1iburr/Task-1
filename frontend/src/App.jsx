import { useState } from "react";
import ChatHeader from "./components/ChatHeader";
import ChatInput from "./components/ChatInput";
import MessageList from "./components/MessageList";
import SuggestedPrompts from "./components/SuggestedPrompts";
import { resetChatSession, sendChatMessage } from "./services/chatApi";

const MAX_MESSAGE_LENGTH = 500;

function createInitialMessages() {
  return [
    {
      id: "welcome-msg",
      sender: "bot",
      intent: "system",
      text: "Hello! I am a rule-based chatbot using predefined regex patterns. Ask me for help, the current time or date, or a joke.",
    },
  ];
}

export default function App() {
  const [messages, setMessages] = useState(createInitialMessages);
  const [inputValue, setInputValue] = useState("");
  const [conversationId, setConversationId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSend = async (rawText) => {
    const trimmed = rawText.trim();
    if (!trimmed || isLoading) {
      return;
    }

    setError(null);
    const userMessage = {
      id: `user-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
      sender: "user",
      text: trimmed,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputValue("");
    setIsLoading(true);

    try {
      const data = await sendChatMessage(trimmed, conversationId);
      if (data.conversation_id) {
        setConversationId(data.conversation_id);
      }

      const botMessage = {
        id: `bot-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
        sender: "bot",
        intent: data.intent,
        text: data.reply,
      };
      setMessages((prev) => [...prev, botMessage]);
    } catch (err) {
      setError(
        err instanceof Error
          ? `${err.message} Ensure the Flask API is running on port 5000.`
          : "Unable to reach the chatbot API."
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleReset = async () => {
    if (isLoading) {
      return;
    }

    setError(null);
    if (conversationId) {
      try {
        await resetChatSession(conversationId);
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Failed to reset server session context."
        );
      }
    }

    setMessages(createInitialMessages());
    setInputValue("");
  };

  return (
    <main className="app-shell">
      <div className="chat-card">
        <ChatHeader onReset={handleReset} isLoading={isLoading} />

        {error && (
          <div className="error-banner" role="alert">
            <span>{error}</span>
            <button
              type="button"
              className="error-dismiss"
              onClick={() => setError(null)}
              aria-label="Dismiss error"
            >
              ×
            </button>
          </div>
        )}

        <MessageList messages={messages} isLoading={isLoading} />

        <SuggestedPrompts onSelect={handleSend} disabled={isLoading} />

        <ChatInput
          value={inputValue}
          onChange={setInputValue}
          onSubmit={handleSend}
          isLoading={isLoading}
          maxLength={MAX_MESSAGE_LENGTH}
        />
      </div>
    </main>
  );
}
