
import unittest
from unittest.mock import MagicMock, patch

from backend.app.monitoring import health_check


class DatabaseHealthTests(unittest.TestCase):

    @patch.object(health_check, "send_alert_if_needed")
    def test_successful_database_connection(self, mock_alert):
        with patch.object(health_check.engine, "connect") as mock_connect:
            mock_connect.return_value.__enter__.return_value = MagicMock()

            result = health_check.check_database_connection()

        self.assertTrue(result)
        mock_alert.assert_not_called()

    @patch.object(health_check, "send_alert_if_needed")
    def test_failed_database_connection_sends_alert(self, mock_alert):
        with patch.object(
            health_check.engine,
            "connect",
            side_effect=Exception("Database unavailable")
        ):
            result = health_check.check_database_connection()

        self.assertFalse(result)

        mock_alert.assert_called_once_with(
            "database_connection",
            "Database connection",
            "Connection failed",
            "Database must be reachable"
        )


if __name__ == "__main__":
    unittest.main()
