import os
import logging
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[3]
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger("eventlink.telegram")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def send_telegram_alert(message: str) -> bool:
    """Send an alert message to the configured Telegram chat."""

    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        logger.warning("Telegram credentials are not configured.")
        return False

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()

        logger.info("Telegram alert sent successfully.")
        return True

    except requests.RequestException as error:
        logger.error(
            "Failed to send Telegram alert. Error type: %s",
            type(error).__name__
        )
        return False


def send_metric_alert(metric: str, value: str, threshold: str) -> bool:
    """Send a monitoring alert with metric, value and threshold."""

    message = (
        "\U0001F6A8 EVENTLINK ALERT\n\n"
        f"Metric: {metric}\n"
        f"Current value: {value}\n"
        f"Threshold: {threshold}"
    )

    return send_telegram_alert(message)
