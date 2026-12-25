import unittest
from unittest.mock import patch, Mock

from backend.app.monitoring import health_check


class HealthCheckTests(unittest.TestCase):

    def setUp(self):
        health_check.consecutive_failures = 0

    def tearDown(self):
        health_check.consecutive_failures = 0

    @patch("backend.app.monitoring.health_check.requests.get")
    def test_successful_health_check(self, mock_get):
        mock_get.return_value = Mock(status_code=200)

        result = health_check.check_backend_health()

        self.assertTrue(result)
        self.assertEqual(health_check.consecutive_failures, 0)

    @patch("backend.app.monitoring.health_check.requests.get")
    def test_failed_health_check_increments_counter(self, mock_get):
        mock_get.return_value = Mock(status_code=500)

        result = health_check.check_backend_health()

        self.assertFalse(result)
        self.assertEqual(health_check.consecutive_failures, 1)

    @patch("backend.app.monitoring.health_check.send_alert_if_needed")
    @patch("backend.app.monitoring.health_check.requests.get")
    def test_alert_after_three_consecutive_failures(
        self, mock_get, mock_alert
    ):
        mock_get.return_value = Mock(status_code=500)

        for _ in range(3):
            health_check.check_backend_health()

        self.assertEqual(health_check.consecutive_failures, 3)
        mock_alert.assert_called_once()


if __name__ == "__main__":
    unittest.main()
