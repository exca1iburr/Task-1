"""Integration tests for end-to-end chat flow, context, and edge cases."""

from datetime import datetime
import unittest

from chatbot.conversation import ChatBot


class TestChatFlow(unittest.TestCase):
    def setUp(self) -> None:
        self.fixed_now = datetime(2026, 12, 11, 14, 30, 0)
        self.bot = ChatBot(
            now_fn=lambda: self.fixed_now,
            chooser=lambda items: items[0],
        )

    def test_case_whitespace_and_punctuation_flow(self) -> None:
        res = self.bot.handle_message("   HELLO!!!   ")
        self.assertEqual(res["original"], "   HELLO!!!   ")
        self.assertEqual(res["normalized"], "hello")
        self.assertEqual(res["intent"], "greeting")

    def test_empty_and_overlong_input_handled_safely(self) -> None:
        empty_res = self.bot.handle_message("    ")
        self.assertEqual(empty_res["intent"], "empty")

        long_res = self.bot.handle_message("hello " * 100)
        self.assertEqual(long_res["intent"], "invalid_length")

    def test_joke_followup_context_yes_no_and_interrupt(self) -> None:
        joke_res = self.bot.handle_message("Tell me a joke")
        self.assertEqual(joke_res["intent"], "joke")
        self.assertEqual(self.bot.state["pending_intent"], "joke_followup")

        yes_res = self.bot.handle_message("yes!")
        self.assertEqual(yes_res["intent"], "joke")
        self.assertEqual(self.bot.state["pending_intent"], "joke_followup")

        no_res = self.bot.handle_message("No thanks")
        self.assertEqual(no_res["intent"], "joke_decline")
        self.assertIsNone(self.bot.state["pending_intent"])

        self.bot.handle_message("Make me laugh")
        time_res = self.bot.handle_message("What time is it?")
        self.assertEqual(time_res["intent"], "time")
        self.assertIn("2:30 PM", time_res["reply"])
        self.assertIsNone(self.bot.state["pending_intent"])

    def test_reset_clears_conversation_state(self) -> None:
        self.bot.handle_message("tell me a joke")
        self.assertEqual(self.bot.state["pending_intent"], "joke_followup")

        reset_res = self.bot.handle_message("reset")
        self.assertEqual(reset_res["intent"], "reset")
        self.assertIsNone(self.bot.state["pending_intent"])
        self.assertIsNone(self.bot.state["last_intent"])

    def test_labelled_evaluation_set(self) -> None:
        labelled = [
            ("Hey there", "greeting"),
            ("Good evening!", "greeting"),
            ("See you soon", "goodbye"),
            ("Thx!", "thanks"),
            ("Who are you?", "bot_identity"),
            ("What can you do?", "help"),
            ("How are you doing?", "how_are_you"),
            ("Current time please", "time"),
            ("Today's date?", "date"),
            ("What is the weather forecast?", "live_data"),
            ("Can you tell me a joke?", "joke"),
            ("Hi, tell me the time", "time"),
            ("Thanks, goodbye!", "goodbye"),
            ("Explain quantum mechanics", "fallback"),
            ("What is this project about?", "fallback"),
        ]
        correct = sum(
            1 for text, expected in labelled if self.bot.handle_message(text)["intent"] == expected
        )
        self.assertEqual(correct, len(labelled))


if __name__ == "__main__":
    unittest.main()
