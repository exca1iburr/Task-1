"""Rule-based chatbot package."""

from chatbot.conversation import ChatBot
from chatbot.intent_matcher import IntentMatcher, MatchResult, load_intents_config, validate_intents_config
from chatbot.preprocessor import PreprocessedMessage, normalize_message, preprocess_text
from chatbot.response_handler import ResponseHandler

__all__ = [
    "ChatBot",
    "IntentMatcher",
    "MatchResult",
    "PreprocessedMessage",
    "ResponseHandler",
    "load_intents_config",
    "normalize_message",
    "preprocess_text",
    "validate_intents_config",
]
