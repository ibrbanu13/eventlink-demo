
import unittest
from unittest.mock import patch

from backend.app.monitoring.metrics import MonitoringMetrics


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


if __name__ == "__main__":
    unittest.main()