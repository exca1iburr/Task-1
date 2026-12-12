"""Health and chat API routes for the rule-based chatbot."""

from collections import OrderedDict
from uuid import uuid4

from flask import Blueprint, jsonify, request

from chatbot.conversation import MAX_MESSAGE_LENGTH, ChatBot
from chatbot.intent_matcher import load_intents_config

chat_bp = Blueprint("chat", __name__, url_prefix="/api")

_MAX_SESSIONS = 500
_MAX_CONVERSATION_ID_LENGTH = 100


class _SessionStore:
    """Bounded in-memory store holding short-term state per conversation_id."""

    def __init__(self, max_sessions: int = _MAX_SESSIONS) -> None:
        self._max_sessions = max_sessions
        self._sessions: OrderedDict[str, ChatBot] = OrderedDict()
        self._intents_config = load_intents_config()

    def get_or_create(self, conversation_id: str) -> ChatBot:
        if conversation_id in self._sessions:
            self._sessions.move_to_end(conversation_id)
            return self._sessions[conversation_id]

        bot = ChatBot(intents_config=self._intents_config)
        self._sessions[conversation_id] = bot
        if len(self._sessions) > self._max_sessions:
            self._sessions.popitem(last=False)
        return bot

    def reset(self, conversation_id: str) -> None:
        if conversation_id in self._sessions:
            self._sessions[conversation_id].reset()


_session_store = _SessionStore()


def _parse_conversation_id(payload: dict) -> tuple[str | None, str | None]:
    raw_id = payload.get("conversation_id")
    if raw_id is None:
        return str(uuid4()), None
    if not isinstance(raw_id, str) or not raw_id.strip():
        return None, "'conversation_id' must be a non-empty string when provided."
    trimmed = raw_id.strip()
    if len(trimmed) > _MAX_CONVERSATION_ID_LENGTH:
        return None, f"'conversation_id' must be under {_MAX_CONVERSATION_ID_LENGTH} characters."
    return trimmed, None


@chat_bp.get("/health")
def health():
    """Return service health status."""
    return jsonify({"status": "ok"}), 200


@chat_bp.post("/chat")
def chat():
    """Process a user message and return the matched rule-based reply."""
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    message = payload.get("message")
    if not isinstance(message, str):
        return jsonify({"error": "'message' must be a string."}), 400

    stripped = message.strip()
    if not stripped:
        return jsonify({"error": "Message cannot be empty."}), 400

    if len(stripped) > MAX_MESSAGE_LENGTH:
        return (
            jsonify(
                {"error": f"Message exceeds maximum length of {MAX_MESSAGE_LENGTH} characters."}
            ),
            400,
        )

    conversation_id, id_error = _parse_conversation_id(payload)
    if id_error is not None or conversation_id is None:
        return jsonify({"error": id_error}), 400

    bot = _session_store.get_or_create(conversation_id)
    result = bot.handle_message(message)

    return (
        jsonify(
            {
                "reply": result["reply"],
                "intent": result["intent"],
                "conversation_id": conversation_id,
            }
        ),
        200,
    )


@chat_bp.post("/reset")
def reset_conversation():
    """Clear short-term context for a conversation session."""
    payload = request.get_json(silent=True)
    if payload is None:
        payload = {}
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    conversation_id, id_error = _parse_conversation_id(payload)
    if id_error is not None or conversation_id is None:
        return jsonify({"error": id_error}), 400

    _session_store.reset(conversation_id)
    return jsonify({"status": "reset", "conversation_id": conversation_id}), 200
