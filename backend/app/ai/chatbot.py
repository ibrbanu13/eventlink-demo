
import os
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

from backend.app.monitoring.metrics import metrics
from backend.app.monitoring.logger import get_logger

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

GEMINI_URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    "models/gemini-3.5-flash-lite:generateContent"
)

logger = get_logger("eventlink.ai")


def get_event_value(event, key):
    if isinstance(event, dict):
        return event.get(key)
    return getattr(event, key, None)


def answer_event_question(question, events):
    if not GEMINI_API_KEY:
        return "The AI assistant is currently unavailable."

    if not question or not question.strip():
        return "Please enter a question."

    event_context = []

    for event in events:
        event_context.append({
            "title": get_event_value(event, "title"),
            "description": get_event_value(event, "description"),
            "category": get_event_value(event, "category"),
            "location": get_event_value(event, "location"),
            "date": str(get_event_value(event, "date"))
        })

    prompt = f"""
You are EventLink's student event assistant.
Answer questions using ONLY the event information below.
Do not invent events, dates, locations or details.
If the information is unavailable, clearly say so.
Be friendly, concise and helpful.

Available events:
{event_context}

Student's question:
{question}
"""

    start_time = time.perf_counter()

    try:
        response = requests.post(
            GEMINI_URL,
            params={"key": GEMINI_API_KEY},
            json={
                "contents": [
                    {"parts": [{"text": prompt}]}
                ]
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        answer = data["candidates"][0]["content"]["parts"][0]["text"]

        elapsed = time.perf_counter() - start_time
        metrics.record_ai_request(True, elapsed)

        logger.info(
            "AI request completed in %.2f seconds",
            elapsed
        )

        return answer

    except (
        requests.RequestException,
        KeyError,
        IndexError,
        ValueError,
        TypeError
    ):
        elapsed = time.perf_counter() - start_time

        metrics.record_ai_request(False, elapsed)
        logger.exception("AI request failed")

        return "Sorry, I couldn't answer that right now. Please try again."

