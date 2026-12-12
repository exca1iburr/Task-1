# Rule-Based Chatbot with Predefined Responses

A modular Python rule-based chatbot with a terminal CLI, an optional Flask REST API, and an optional React + Vite web interface. It normalizes text input, matches messages against priority-ordered regular expressions defined in JSON, and returns scripted or dynamic system-clock responses without using generative AI.

## Project Structure

```text
TASK_3/
├── README.md
├── requirements.txt
├── .gitignore
├── chatbot/
│   ├── __init__.py
│   ├── main.py              # Terminal REPL interface
│   ├── preprocessor.py      # Text normalization utilities
│   ├── intent_matcher.py    # JSON validation & priority regex matcher
│   ├── response_handler.py  # Template selection & dynamic date/time formatting
│   ├── conversation.py      # Chat controller & short-term follow-up context
│   └── intents.json         # Configurable intent rules and response templates
├── backend/
│   ├── __init__.py
│   ├── app.py               # Flask app factory & CORS configuration
│   └── routes/
│       ├── __init__.py
│       └── chat.py          # /api/health, /api/chat, /api/reset endpoints
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── App.css
│       ├── main.jsx
│       ├── components/
│       └── services/
│           └── chatApi.js
├── tests/
│   ├── __init__.py
│   ├── test_preprocessor.py
│   ├── test_intent_matcher.py
│   ├── test_responses.py
│   ├── test_chat_flow.py
│   └── test_api.py
└── docs/
    └── architecture.md
```

## Setup and Running

### 1. Terminal Chatbot (Core MVP)

Uses Python 3.10+ standard library only:

```powershell
python -m chatbot.main
```

### 2. Optional Flask API

Install Python dependencies if not already present:

```powershell
pip install -r requirements.txt
python -m backend.app
```

API endpoints (default `http://127.0.0.1:5000`):
- `GET /api/health` -> `{"status": "ok"}`
- `POST /api/chat` -> accepts `{"message": "...", "conversation_id": "..."}` and returns `{"reply": "...", "intent": "...", "conversation_id": "..."}`
- `POST /api/reset` -> clears short-term context for `conversation_id`

### 3. Optional React + Vite UI

```powershell
cd frontend
npm install
npm run dev
```

Vite serves the web interface on `http://localhost:5173` and proxies `/api/*` requests to `http://127.0.0.1:5000`.

### 4. Running Tests

```powershell
python -m unittest discover -s tests -v
```

## Supported Intents

| Intent | Priority | Example Phrases |
| --- | --- | --- |
| `goodbye` | 100 | `bye`, `goodbye`, `see you` |
| `reset` | 95 | `reset`, `clear`, `start over` |
| `time` | 81 | `what time is it`, `current time` |
| `date` | 80 | `what's today's date`, `current date` |
| `live_data` | 75 | `weather`, `forecast`, `news`, `stocks` |
| `joke` | 60 | `tell me a joke`, `make me laugh` |
| `help` | 55 | `help`, `what can you do`, `capabilities` |
| `bot_identity` | 50 | `who are you`, `what are you` |
| `how_are_you` | 40 | `how are you`, `how's it going` |
| `thanks` | 20 | `thanks`, `thank you`, `thx` |
| `greeting` | 10 | `hi`, `hello`, `hey`, `good morning` |
| `fallback` | 0 | Any unmatched message |

## Adding a New Intent

Add an entry to `chatbot/intents.json` with an integer `priority`, regex `patterns`, and at least one template in `responses`:

```json
"creator": {
  "priority": 45,
  "description": "Explain who created the chatbot.",
  "patterns": ["\\bwho made you\\b", "\\bwho created you\\b"],
  "responses": ["I was built as a rule-based AI/NLP internship project."]
}
```

Use `^...$` anchors for exact matches and `\\b...\\b` word boundaries for keyword matches. Higher `priority` numbers are evaluated first.

## Limitations

- Matches only predefined regular-expression rules; it does not understand arbitrary natural language or unseen slang/typos.
- Has no internet or external API access (live weather, news, or stock queries return an honest limitation notice).
- Stores only short-term in-memory follow-up state (`pending_intent`, `last_intent`) per session and does not persist chat logs.
