"""API tests for the optional Flask backend."""

import unittest

from backend.app import create_app


class TestFlaskAPI(unittest.TestCase):
    def setUp(self) -> None:
        app = create_app()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_health_endpoint(self) -> None:
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "ok"})

    def test_chat_endpoint_returns_reply_intent_and_conversation_id(self) -> None:
        response = self.client.post(
            "/api/chat",
            json={"message": "Hello!", "conversation_id": "test-session-1"},
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["intent"], "greeting")
        self.assertEqual(data["conversation_id"], "test-session-1")
        self.assertIsInstance(data["reply"], str)
        self.assertTrue(len(data["reply"]) > 0)

    def test_chat_endpoint_generates_conversation_id_when_omitted(self) -> None:
        response = self.client.post("/api/chat", json={"message": "Who are you?"})
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["intent"], "bot_identity")
        self.assertTrue(data["conversation_id"])

    def test_chat_endpoint_preserves_joke_followup_and_reset_clears_it(self) -> None:
        session_id = "joke-session"
        r1 = self.client.post(
            "/api/chat",
            json={"message": "Tell me a joke", "conversation_id": session_id},
        )
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r1.get_json()["intent"], "joke")

        r2 = self.client.post(
            "/api/chat",
            json={"message": "yes", "conversation_id": session_id},
        )
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r2.get_json()["intent"], "joke")

        reset_res = self.client.post("/api/reset", json={"conversation_id": session_id})
        self.assertEqual(reset_res.status_code, 200)
        self.assertEqual(reset_res.get_json()["status"], "reset")

        # After reset, a bare "yes" should no longer trigger another joke.
        r3 = self.client.post(
            "/api/chat",
            json={"message": "yes", "conversation_id": session_id},
        )
        self.assertEqual(r3.status_code, 200)
        self.assertEqual(r3.get_json()["intent"], "fallback")

    def test_chat_endpoint_rejects_empty_invalid_and_overlong_payloads(self) -> None:
        empty_res = self.client.post("/api/chat", json={"message": "   "})
        self.assertEqual(empty_res.status_code, 400)

        missing_res = self.client.post("/api/chat", json={})
        self.assertEqual(missing_res.status_code, 400)

        non_json = self.client.post("/api/chat", data="hello", content_type="text/plain")
        self.assertEqual(non_json.status_code, 400)

        overlong_res = self.client.post("/api/chat", json={"message": "a" * 501})
        self.assertEqual(overlong_res.status_code, 400)

        bad_id_res = self.client.post(
            "/api/chat",
            json={"message": "hello", "conversation_id": "   "},
        )
        self.assertEqual(bad_id_res.status_code, 400)


if __name__ == "__main__":
    unittest.main()
