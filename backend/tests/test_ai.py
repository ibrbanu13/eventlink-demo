import unittest
from datetime import date, datetime, timedelta
from unittest.mock import patch, Mock

import requests

from backend.app.ai.recommendations import recommend_events
from app.ai.chatbot import answer_event_question, get_date_context


class RecommendationTests(unittest.TestCase):

    def test_recommendations_exclude_registered_events(self):
        future_date = (date.today() + timedelta(days=5)).isoformat()

        events = [
            {"id": 1, "category": "Technology", "date": future_date},
            {"id": 2, "category": "Technology", "date": future_date},
        ]

        rsvps = [{"user_id": 1, "event_id": 1}]

        result = recommend_events(1, events, rsvps)

        self.assertEqual([event["id"] for event in result], [2])

    def test_recommendations_exclude_past_events(self):
        past_date = (date.today() - timedelta(days=5)).isoformat()

        events = [
            {"id": 1, "category": "Technology", "date": past_date},
        ]

        rsvps = [{"user_id": 1, "event_id": 1}]

        result = recommend_events(1, events, rsvps)

        self.assertEqual(result, [])

    def test_no_recommendations_without_rsvp_history(self):
        events = [
            {
                "id": 1,
                "category": "Technology",
                "date": (date.today() + timedelta(days=5)).isoformat()
            }
        ]

        result = recommend_events(1, events, [])

        self.assertEqual(result, [])


class ChatbotTests(unittest.TestCase):

    @patch("app.ai.chatbot.requests.post")
    def test_chatbot_returns_gemini_answer(self, mock_post):
        mock_response = Mock()
        mock_response.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [{"text": "The event is at ADA University."}]
                    }
                }
            ]
        }

        mock_post.return_value = mock_response

        events = [
            {
                "title": "AI Workshop",
                "location": "ADA University",
                "date": "2026-12-20"
            }
        ]

        result = answer_event_question(
            "Where is the workshop?",
            events
        )

        self.assertEqual(result, "The event is at ADA University.")

    @patch("app.ai.chatbot.requests.post")
    def test_chatbot_excludes_past_events_from_prompt(self, mock_post):
        past_date = (date.today() - timedelta(days=5)).isoformat()
        future_date = (date.today() + timedelta(days=5)).isoformat()

        events = [
            {
                "title": "Past Workshop",
                "location": "ADA University",
                "date": past_date
            },
            {
                "title": "Upcoming Workshop",
                "location": "ADA University",
                "date": future_date
            }
        ]

        mock_response = Mock()
        mock_response.json.return_value = {
            "candidates": [
                {
                    "content": {
                        "parts": [{"text": "Upcoming event found."}]
                    }
                }
            ]
        }

        mock_post.return_value = mock_response

        answer_event_question(
            "What upcoming events are available?",
            events
        )

        prompt = (
            mock_post.call_args.kwargs["json"]
            ["contents"][0]["parts"][0]["text"]
        )

        self.assertNotIn("Past Workshop", prompt)
        self.assertIn("Upcoming Workshop", prompt)

    def test_next_month_calculation(self):
        test_cases = [
            (
                datetime(2026, 12, 25),
                "January 2027",
                "2027-01-01",
                "2027-01-31"
            ),
            (
                datetime(2027, 1, 15),
                "February 2027",
                "2027-02-01",
                "2027-02-28"
            ),
            (
                datetime(2026, 11, 10),
                "December 2026",
                "2026-12-01",
                "2026-12-31"
            ),
        ]

        for test_datetime, expected_month, expected_start, expected_end in test_cases:
            with self.subTest(current_date=test_datetime):
                with patch("app.ai.chatbot.datetime") as mock_datetime:
                    mock_datetime.now.return_value = test_datetime

                    result = get_date_context()

                    self.assertEqual(
                        result["next_month"],
                        expected_month
                    )
                    self.assertEqual(
                        result["next_month_start"],
                        expected_start
                    )
                    self.assertEqual(
                        result["next_month_end"],
                        expected_end
                    )

    @patch("app.ai.chatbot.requests.post")
    def test_chatbot_includes_date_context_in_prompt(self, mock_post):
        with patch("app.ai.chatbot.datetime") as mock_datetime:
            mock_datetime.now.return_value = datetime(2026, 12, 25)

            mock_response = Mock()
            mock_response.json.return_value = {
                "candidates": [
                    {
                        "content": {
                            "parts": [{"text": "Test answer"}]
                        }
                    }
                ]
            }

            mock_post.return_value = mock_response

            answer_event_question(
                "What events are happening next month?",
                []
            )

            prompt = (
                mock_post.call_args.kwargs["json"]
                ["contents"][0]["parts"][0]["text"]
            )

            self.assertIn("Current date in Azerbaijan:", prompt)
            self.assertIn("January 2027", prompt)
            self.assertIn("2027-01-01", prompt)
            self.assertIn("2027-01-31", prompt)

    @patch("app.ai.chatbot.requests.post")
    def test_chatbot_safe_fallback_on_error(self, mock_post):
        mock_post.side_effect = requests.Timeout()

        result = answer_event_question(
            "Tell me about events",
            []
        )

        self.assertEqual(
            result,
            "Sorry, I couldn't answer that right now. Please try again."
        )


if __name__ == "__main__":
    unittest.main()
