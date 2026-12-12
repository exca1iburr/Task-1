"""Unit tests for text preprocessing."""

import unittest

from chatbot.preprocessor import normalize_message, preprocess_text


class TestPreprocessor(unittest.TestCase):
    def test_lowercasing_and_whitespace_normalization(self) -> None:
        self.assertEqual(preprocess_text("   HeLLo   WoRLD   "), "hello world")

    def test_punctuation_normalization_strips_trailing_symbols(self) -> None:
        self.assertEqual(preprocess_text("HELLO!!!"), "hello")
        self.assertEqual(preprocess_text("Hi, there?!"), "hi there")

    def test_punctuation_normalization_preserves_internal_apostrophes(self) -> None:
        self.assertEqual(preprocess_text("What's today's date???"), "what's today's date")
        self.assertEqual(preprocess_text("'hello'"), "hello")

    def test_punctuation_only_normalizes_to_empty_string(self) -> None:
        self.assertEqual(preprocess_text("???!!!"), "")

    def test_disable_punctuation_normalization(self) -> None:
        self.assertEqual(
            preprocess_text("  HELLO!!!  ", normalize_punctuation=False),
            "hello!!!",
        )

    def test_normalize_message_preserves_original(self) -> None:
        result = normalize_message("  HELLO!!!  ")
        self.assertEqual(result.original, "  HELLO!!!  ")
        self.assertEqual(result.normalized, "hello")

    def test_non_string_raises_type_error(self) -> None:
        with self.assertRaises(TypeError):
            preprocess_text(123)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
