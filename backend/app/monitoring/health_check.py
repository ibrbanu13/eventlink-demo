
import requests

from backend.app.monitoring.logger import get_logger
from backend.app.monitoring.alerts import send_alert_if_needed

logger = get_logger("eventlink.health")

consecutive_failures = 0


def check_backend_health(url="http://127.0.0.1:8000/health"):
    """Check backend health and alert after 3 consecutive failures."""

    global consecutive_failures

    try:
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            consecutive_failures = 0
            logger.info("Backend health check successful.")
            return True

        consecutive_failures += 1

    except requests.RequestException as error:
        consecutive_failures += 1
        logger.error("Backend health check error: %s", error)

    logger.warning(
        "Backend health check failed. Consecutive failures: %s",
        consecutive_failures
    )

    if consecutive_failures >= 3:
        send_alert_if_needed(
            "backend_health",
            "Backend health check",
            f"{consecutive_failures} consecutive failures",
            "3 consecutive failures"
        )

    return False



