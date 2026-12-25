import time

from backend.app.monitoring.health_check import (
    check_backend_health,
    check_database_connection
)
from backend.app.monitoring.logger import get_logger

logger = get_logger("eventlink.monitor")


def run_monitoring(interval=60):
    """Run backend and database health checks periodically."""

    if interval <= 0:
        raise ValueError("Monitoring interval must be positive.")

    logger.info("EventLink monitoring started.")

    while True:
        try:
            check_backend_health()
            check_database_connection()

        except Exception:
            logger.exception("Monitoring cycle failed.")

        time.sleep(interval)


if __name__ == "__main__":
    run_monitoring()