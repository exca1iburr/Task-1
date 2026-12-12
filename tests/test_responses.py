"""Unit tests for response selection and dynamic date/time formatting."""

from datetime import datetime
import unittest

from chatbot.intent_matcher import load_intents_config
from chatbot.response_handler import ResponseHandler


class TestResponseHandler(unittest.TestCase):
    def setUp(self) -> None:
        self.config = load_intents_config()
        self.fixed_now = datetime(2026, 12, 5, 9, 7, 0)
        self.handler = ResponseHandler(
            self.config,
            now_fn=lambda: self.fixed_now,
            chooser=lambda items: items[0],
        )

    def test_static_intent_returns_configured_template(self) -> None:
        for intent in ("greeting", "goodbye", "thanks", "help", "bot_identity", "joke", "fallback"):
            with self.subTest(intent=intent):
                reply, returned_intent = self.handler.get_response(intent)
                self.assertEqual(returned_intent, intent)
                self.assertIn(reply, self.config[intent]["responses"])

    def test_time_handler_formats_clock_value(self) -> None:
        reply, intent = self.handler.get_response("time")
        self.assertEqual(intent, "time")
        self.assertIn("9:07 AM", reply)

    def test_date_handler_formats_calendar_date(self) -> None:
        reply, intent = self.handler.get_response("date")
        self.assertEqual(intent, "date")
        self.assertIn("Saturday, December 5, 2026", reply)

    def test_unknown_intent_raises_key_error(self) -> None:
        with self.assertRaises(KeyError):
            self.handler.get_response("nonexistent_intent")


if __name__ == "__main__":
    unittest.main()
