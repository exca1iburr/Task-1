# Architecture Overview

## Layered Pipeline

```text
Terminal CLI / React Web UI
          |
          v
  Flask API (optional)  ---> /api/health, /api/chat, /api/reset
          |
          v
     ChatBot Controller (chatbot/conversation.py)
          |
          v
    Text Preprocessor (chatbot/preprocessor.py)
          |
          v
     Intent Matcher (chatbot/intent_matcher.py) <---- chatbot/intents.json
          |
          v
    Response Handler (chatbot/response_handler.py)
       |        |
       |        +---- Dynamic system-clock handlers (time, date)
       +------------ Scripted template selection
```

## Design Principles

1. **Rule-Based Only:** No generative AI or external LLM calls. All replies come from templates in `chatbot/intents.json` plus system-clock formatting for `time` and `date`.
2. **Deterministic Priority:** Rules are compiled at startup and sorted by `(-priority, intent_name)` so ambiguous inputs resolve consistently (e.g., `goodbye` at `100` beats `thanks` at `20`).
3. **Careful Normalization:** `preprocess_text` lowercases text, normalizes whitespace, and strips edge punctuation while keeping internal apostrophes (`what's`, `today's`), while preserving the original input string.
4. **Minimal Context State:** `ChatBot.state` tracks only `pending_intent` and `last_intent` in memory (for joke follow-ups). No message history or personal data is persisted.
5. **Input Safety:** Message length is capped at `500` characters, empty messages are rejected, user text is never executed as code, and the React UI renders messages via JSX text nodes rather than raw HTML.
