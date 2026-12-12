"""Text preprocessing utilities for the rule-based chatbot."""

from dataclasses import dataclass
import re

_NON_WORD_EXCEPT_APOSTROPHE_RE = re.compile(r"(?<!\w)'|'(?!\w)|[^\w\s']")
_WHITESPACE_RE = re.compile(r"\s+")


@dataclass(frozen=True)
class PreprocessedMessage:
    """Stores both the raw user message and its normalized form."""

    original: str
    normalized: str


def preprocess_text(text: str, normalize_punctuation: bool = True) -> str:
    """Normalize user input for deterministic rule matching.

    1. Convert to lowercase and strip surrounding whitespace.
    2. Optionally strip punctuation while preserving internal apostrophes.
    3. Collapse repeated whitespace into single spaces.
    """
    if not isinstance(text, str):
        raise TypeError("Input text must be a string.")

    cleaned = text.strip().lower()
    if normalize_punctuation:
        cleaned = _NON_WORD_EXCEPT_APOSTROPHE_RE.sub(" ", cleaned)

    return _WHITESPACE_RE.sub(" ", cleaned).strip()


def normalize_message(text: str, normalize_punctuation: bool = True) -> PreprocessedMessage:
    """Return both the preserved original message and normalized text."""
    return PreprocessedMessage(
        original=text,
        normalized=preprocess_text(text, normalize_punctuation=normalize_punctuation),
    )
