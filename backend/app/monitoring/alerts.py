
import time

from backend.app.monitoring.metrics import metrics
from backend.app.monitoring.telegram_alerts import send_metric_alert
from backend.app.monitoring.logger import get_logger

logger = get_logger("eventlink.alerts")

ALERT_COOLDOWN = 300
last_alerts = {}


def send_alert_if_needed(key, metric, value, threshold):
    """Prevent repeated alerts during the cooldown period."""

    now = time.time()
    last_sent = last_alerts.get(key, 0)

    if now - last_sent < ALERT_COOLDOWN:
        return

    sent = send_metric_alert(metric, value, threshold)

    if sent:
        last_alerts[key] = now


def check_monitoring_thresholds():

    # Server errors: more than 10 within 5 minutes
    server_errors = metrics.get_server_error_count()

    if server_errors > 10:
        send_alert_if_needed(
            "server_errors",
            "Server errors (5 minutes)",
            str(server_errors),
            "> 10"
        )

    # RSVP errors: 5 or more within 1 minute
    rsvp_errors = metrics.get_rsvp_error_count()

    if rsvp_errors >= 5:
        send_alert_if_needed(
            "rsvp_errors",
            "Failed RSVP requests (1 minute)",
            str(rsvp_errors),
            ">= 5"
        )

    # AI failure rate: more than 10% within 10 minutes
    ai_failure_rate = metrics.get_ai_failure_rate()

    if ai_failure_rate > 10:
        send_alert_if_needed(
            "ai_failure_rate",
            "AI failure rate (10 minutes)",
            f"{ai_failure_rate:.1f}%",
            "> 10%"
        )

    # AI average response time: more than 10 seconds
    ai_response_time = metrics.get_average_response_time(ai=True)

    if ai_response_time > 10:
        send_alert_if_needed(
            "ai_response_time",
            "AI average response time (5 minutes)",
            f"{ai_response_time:.1f} seconds",
            "> 10 seconds"
        )

    # API average response time: more than 3 seconds
    api_response_time = metrics.get_average_response_time()

    if api_response_time > 3:
        send_alert_if_needed(
            "api_response_time",
            "API average response time (5 minutes)",
            f"{api_response_time:.1f} seconds",
            "> 3 seconds"
        )

    logger.info("Monitoring thresholds checked.")


