"""Conversation controller managing preprocessing, matching, replies, and context."""

from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path
import random
import re
from typing import Any

from chatbot.intent_matcher import IntentMatcher, load_intents_config
from chatbot.preprocessor import normalize_message
from chatbot.response_handler import ResponseHandler

MAX_MESSAGE_LENGTH = 500

_AFFIRMATIVE_RE = re.compile(r"^(?:yes|yeah|yep|sure|ok|okay|please|another|one more)$")
_NEGATIVE_RE = re.compile(r"^(?:no|nope|nah|no thanks|not now)$")


class ChatBot:
    """Rule-based conversational engine with simple follow-up context."""

    def __init__(
        self,
        intents_path: str | Path | None = None,
        intents_config: dict[str, dict[str, Any]] | None = None,
        normalize_punctuation: bool = True,
        max_message_length: int = MAX_MESSAGE_LENGTH,
        now_fn: Callable[[], datetime] = datetime.now,
        chooser: Callable[[Sequence[str]], str] = random.choice,
    ) -> None:
        config = intents_config if intents_config is not None else load_intents_config(intents_path)
        self.intents_config = config
        self.matcher = IntentMatcher(config)
        self.response_handler = ResponseHandler(config, now_fn=now_fn, chooser=chooser)
        self.normalize_punctuation = normalize_punctuation
        self.max_message_length = max_message_length
        self.state: dict[str, str | None] = {
            "pending_intent": None,
            "last_intent": None,
        }

    def reset(self) -> None:
        """Clear conversation context state."""
        self.state["pending_intent"] = None
        self.state["last_intent"] = None

    def handle_message(self, raw_message: str) -> dict[str, str]:
        """Process a user message and return reply, matched intent, and text forms."""
        if not isinstance(raw_message, str):
            raise TypeError("Message must be a string.")

        stripped = raw_message.strip()
        if not stripped:
            return {
                "original": raw_message,
                "normalized": "",
                "intent": "empty",
                "reply": "Please enter a message so I can help you.",
            }

        if len(stripped) > self.max_message_length:
            return {
                "original": raw_message,
                "normalized": "",
                "intent": "invalid_length",
                "reply": f"Please keep your message under {self.max_message_length} characters.",
            }

        preprocessed = normalize_message(
            raw_message, normalize_punctuation=self.normalize_punctuation
        )

        # Handle simple yes/no follow-up after a joke before normal rule matching.
        if self.state["pending_intent"] == "joke_followup":
            if _AFFIRMATIVE_RE.match(preprocessed.normalized):
                reply, intent = self.response_handler.get_response("joke")
                self.state["last_intent"] = intent
                self.state["pending_intent"] = "joke_followup"
                return {
                    "original": preprocessed.original,
                    "normalized": preprocessed.normalized,
                    "intent": intent,
                    "reply": reply,
                }
            if _NEGATIVE_RE.match(preprocessed.normalized):
                self.state["pending_intent"] = None
                self.state["last_intent"] = "joke_decline"
                return {
                    "original": preprocessed.original,
                    "normalized": preprocessed.normalized,
                    "intent": "joke_decline",
                    "reply": "No problem! Let me know if you want to try something else.",
                }

        match_result = self.matcher.match(preprocessed.normalized)
        if match_result.intent == "reset":
            self.reset()
            reply, intent = self.response_handler.get_response("reset")
            return {
                "original": preprocessed.original,
                "normalized": preprocessed.normalized,
                "intent": intent,
                "reply": reply,
            }

        reply, intent = self.response_handler.get_response(match_result.intent)
        self.state["last_intent"] = intent
        self.state["pending_intent"] = "joke_followup" if intent == "joke" else None

        return {
            "original": preprocessed.original,
            "normalized": preprocessed.normalized,
            "intent": intent,
            "reply": reply,
        }
