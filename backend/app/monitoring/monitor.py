
import time

from backend.app.monitoring.health_check import check_backend_health
from backend.app.monitoring.alerts import check_monitoring_thresholds
from backend.app.monitoring.logger import get_logger

logger = get_logger("eventlink.monitor")


def run_monitoring(interval=60):
    """Run monitoring checks periodically."""

    logger.info("EventLink monitoring started.")

    while True:
        try:
            check_backend_health()
            check_monitoring_thresholds()

        except Exception:
            logger.exception("Monitoring cycle failed.")

        time.sleep(interval)


if __name__ == "__main__":
    run_monitoring()



