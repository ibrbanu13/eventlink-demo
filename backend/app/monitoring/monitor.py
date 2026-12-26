import time

from app.monitoring.health_check import check_backend_health
from app.monitoring.logger import get_logger

logger = get_logger("eventlink.monitor")


def run_monitoring(interval=60):
    """Run backend health checks periodically."""

    if interval <= 0:
        raise ValueError("Monitoring interval must be positive.")

    logger.info("EventLink monitoring started.")

    while True:
        try:
            check_backend_health()

        except Exception:
            logger.exception("Monitoring cycle failed.")

        time.sleep(interval)


if __name__ == "__main__":
    run_monitoring()
