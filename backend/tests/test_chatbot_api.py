import unittest
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.monitoring import alerts
from app.database.connection import get_db
import app.routers.chatbot as chatbot_router


class ChatbotAPITests(unittest.TestCase):

    def setUp(self):
        self.original_overrides = app.dependency_overrides.copy()

        class FakeQuery:
            def all(self):
                return [
                    SimpleNamespace(
                        id=1,
                        title="Python Workshop",
                        description="Learn Python basics",
                        category="Technology",
                        location="ADA University",
                        date="2027-01-15"
                    )
                ]

        class FakeDB:
            def query(self, model):
                return FakeQuery()

        app.dependency_overrides[get_db] = lambda: FakeDB()

    def tearDown(self):
        app.dependency_overrides.clear()
        app.dependency_overrides.update(self.original_overrides)

    @patch.object(alerts, "send_metric_alert", return_value=False)
    @patch.object(
        chatbot_router,
        "answer_event_question",
        return_value="Python Workshop will take place on January 15."
    )
    def test_chatbot_api_returns_answer(self, mock_chatbot, mock_alert):
        with TestClient(app) as client:
            response = client.post(
                "/chatbot/",
                json={
                    "question": "What events are happening next month?"
                }
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "answer": "Python Workshop will take place on January 15."
            }
        )

        mock_chatbot.assert_called_once()

    def test_chatbot_rejects_empty_question(self):
        with TestClient(app) as client:
            response = client.post(
                "/chatbot/",
                json={"question": ""}
            )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
