"""Unit tests for intent configuration validation and deterministic matching."""

import unittest

from chatbot.intent_matcher import IntentMatcher, validate_intents_config


class TestIntentMatcher(unittest.TestCase):
    def setUp(self) -> None:
        self.matcher = IntentMatcher()

    def test_all_core_intents_match(self) -> None:
        cases = [
            ("hi", "greeting"),
            ("good morning", "greeting"),
            ("bye", "goodbye"),
            ("see you later", "goodbye"),
            ("thank you", "thanks"),
            ("help", "help"),
            ("what can you do", "help"),
            ("who are you", "bot_identity"),
            ("what are you", "bot_identity"),
            ("how's it going", "how_are_you"),
            ("tell me a joke", "joke"),
            ("what time is it", "time"),
            ("what's today's date", "date"),
            ("what is the weather", "live_data"),
            ("reset", "reset"),
            ("unmatched gibberish xyz", "fallback"),
        ]
        for text, expected_intent in cases:
            with self.subTest(text=text):
                self.assertEqual(self.matcher.match(text).intent, expected_intent)

    def test_word_boundaries_prevent_partial_false_matches(self) -> None:
        for text in ("this", "which", "history", "nothing", "goodbyeing", "how do i reset my password"):
            with self.subTest(text=text):
                self.assertEqual(self.matcher.match(text).intent, "fallback")

    def test_priority_resolves_ambiguous_multi_intent_inputs(self) -> None:
        self.assertEqual(self.matcher.match("hi what time is it").intent, "time")
        self.assertEqual(self.matcher.match("thanks bye").intent, "goodbye")
        self.assertEqual(self.matcher.match("hello help me").intent, "help")
        self.assertEqual(self.matcher.match("start over and tell me a joke").intent, "reset")

    def test_empty_normalized_text_returns_fallback(self) -> None:
        self.assertEqual(self.matcher.match("").intent, "fallback")

    def test_equal_priority_tie_break_is_deterministic(self) -> None:
        config = {
            "beta": {"priority": 50, "patterns": ["\\bshared\\b"], "responses": ["Beta"]},
            "alpha": {"priority": 50, "patterns": ["\\bshared\\b"], "responses": ["Alpha"]},
            "fallback": {"priority": 0, "patterns": [], "responses": ["Fallback"]},
        }
        matcher = IntentMatcher(config)
        self.assertEqual(matcher.match("shared keyword").intent, "alpha")

    def test_config_validation_rejects_invalid_configs(self) -> None:
        with self.assertRaises(ValueError):
            validate_intents_config({})
        with self.assertRaises(ValueError):
            validate_intents_config({"greeting": {"priority": 10, "patterns": [], "responses": ["hi"]}})
        with self.assertRaises(ValueError):
            validate_intents_config(
                {
                    "bad_regex": {"priority": 10, "patterns": ["[unclosed"], "responses": ["oops"]},
                    "fallback": {"priority": 0, "patterns": [], "responses": ["Fallback"]},
                }
            )
        with self.assertRaises(ValueError):
            validate_intents_config(
                {
                    "bad_priority": {"priority": True, "patterns": [], "responses": ["hi"]},
                    "fallback": {"priority": 0, "patterns": [], "responses": ["Fallback"]},
                }
            )


if __name__ == "__main__":
    unittest.main()
