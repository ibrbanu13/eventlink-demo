import os
import time
import calendar
import requests
from datetime import date, datetime
from zoneinfo import ZoneInfo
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


def is_upcoming_event(event):
    event_date = get_event_value(event, "date")

    if not event_date:
        return False

    try:
        if isinstance(event_date, str):
            event_date = datetime.fromisoformat(
                event_date.replace("Z", "+00:00")
            )

        if isinstance(event_date, datetime):
            event_date = event_date.date()

        if not isinstance(event_date, date):
            return False

        current_date = datetime.now(
            ZoneInfo("Asia/Baku")
        ).date()

        return event_date >= current_date

    except (ValueError, TypeError):
        return False


def get_date_context():
    current_date = datetime.now(
        ZoneInfo("Asia/Baku")
    ).date()

    if current_date.month == 12:
        next_month_year = current_date.year + 1
        next_month = 1
    else:
        next_month_year = current_date.year
        next_month = current_date.month + 1

    last_day = calendar.monthrange(
        next_month_year,
        next_month
    )[1]

    next_month_start = current_date.replace(
        year=next_month_year,
        month=next_month,
        day=1
    )

    next_month_end = next_month_start.replace(
        day=last_day
    )

    next_month_name = next_month_start.strftime("%B %Y")

    return {
        "current_date": current_date.isoformat(),
        "next_month": next_month_name,
        "next_month_start": next_month_start.isoformat(),
        "next_month_end": next_month_end.isoformat()
    }


def answer_event_question(question, events):
    if not GEMINI_API_KEY:
        metrics.record_ai_request(False, 0)
        logger.error("AI request failed: Gemini API key is not configured.")
        return "The AI assistant is currently unavailable."

    if not question or not question.strip():
        return "Please enter a question."

    date_context = get_date_context()

    event_context = []

    for event in events:
        if not is_upcoming_event(event):
            continue

        event_context.append({
            "title": get_event_value(event, "title"),
            "description": get_event_value(event, "description"),
            "category": get_event_value(event, "category"),
            "location": get_event_value(event, "location"),
            "date": str(get_event_value(event, "date"))
        })

    prompt = f"""
You are EventLink's student event assistant.

Current date in Azerbaijan:
{date_context["current_date"]}

The exact next calendar month is:
{date_context["next_month"]}

Next month starts on:
{date_context["next_month_start"]}

Next month ends on:
{date_context["next_month_end"]}

IMPORTANT DATE RULES:
- Use the provided Azerbaijan date as the reference for all relative dates.
- "Next month" ALWAYS means the exact month and date range provided above.
- Never calculate or guess the next month yourself.
- Never interpret next month as the month after the provided next month.
- Use the correct year.
- Do not invent events or dates.

Answer questions using ONLY the event information below.
When asked about a date range, consider only events whose dates fall within that range.
If no matching events exist, clearly say so.
If information is unavailable, explain that politely.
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