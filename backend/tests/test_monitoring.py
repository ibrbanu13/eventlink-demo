
import unittest
from unittest.mock import patch

from backend.app.monitoring.metrics import MonitoringMetrics
from backend.app.monitoring import alerts


class MonitoringMetricsTests(unittest.TestCase):

    def setUp(self):
        self.metrics = MonitoringMetrics()

    def test_server_error_count(self):
        self.metrics.record_server_error()
        self.assertEqual(self.metrics.get_server_error_count(), 1)

    def test_rsvp_error_count(self):
        self.metrics.record_rsvp_error()
        self.assertEqual(self.metrics.get_rsvp_error_count(), 1)

    def test_ai_failure_rate(self):
        self.metrics.record_ai_request(False, 2)
        self.metrics.record_ai_request(True, 1)

        self.assertEqual(self.metrics.get_ai_failure_rate(), 50.0)

    def test_ai_average_response_time(self):
        self.metrics.record_ai_request(True, 4)
        self.metrics.record_ai_request(True, 6)

        self.assertEqual(
            self.metrics.get_average_response_time(ai=True),
            5.0
        )

    @patch(
        "backend.app.monitoring.alerts.send_metric_alert",
        return_value=True
    )
    def test_api_response_time_alert(self, mock_alert):
        alerts.last_alerts.clear()

        try:
            with (
                patch.object(
                    alerts.metrics,
                    "get_server_error_count",
                    return_value=0
                ),
                patch.object(
                    alerts.metrics,
                    "get_rsvp_error_count",
                    return_value=0
                ),
                patch.object(
                    alerts.metrics,
                    "get_ai_failure_rate",
                    return_value=0
                ),
                patch.object(
                    alerts.metrics,
                    "get_average_response_time",
                    side_effect=lambda ai=False: 0 if ai else 4.0
                )
            ):
                alerts.check_monitoring_thresholds()

            mock_alert.assert_called_once_with(
                "API average response time (5 minutes)",
                "4.0 seconds",
                "> 3 seconds"
            )
        finally:
            alerts.last_alerts.clear()


if __name__ == "__main__":
    unittest.main()
