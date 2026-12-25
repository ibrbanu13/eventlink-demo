
import requests
from sqlalchemy import text

from backend.app.monitoring.logger import get_logger
from backend.app.monitoring.alerts import send_alert_if_needed
from app.database.connection import engine

logger = get_logger("eventlink.health")

consecutive_failures = 0


def check_backend_health(url="http://127.0.0.1:8001/health"):
    """Check backend health and alert after 3 consecutive failures."""

    global consecutive_failures

    try:
        response = requests.get(url, timeout=5)

        if response.status_code == 200:
            consecutive_failures = 0
            logger.info("Backend health check successful.")
            return True

        consecutive_failures += 1
        logger.warning(
            "Backend returned status %s. Consecutive failures: %s",
            response.status_code,
            consecutive_failures
        )

    except requests.RequestException as error:
        consecutive_failures += 1
        logger.error(
            "Backend health check error: %s. Consecutive failures: %s",
            error,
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


def check_database_connection():
    """Check database connectivity and send an alert on failure."""

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("Database connection check successful.")
        return True

    except Exception as error:
        logger.error(
            "Database connection check failed: %s",
            type(error).__name__
        )

        send_alert_if_needed(
            "database_connection",
            "Database connection",
            "Connection failed",
            "Database must be reachable"
        )

        return False
