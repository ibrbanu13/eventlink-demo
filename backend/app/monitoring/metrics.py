
import time
from collections import deque
from threading import Lock


class MonitoringMetrics:
    def __init__(self):
        self.lock = Lock()
        self.server_errors = deque()
        self.rsvp_errors = deque()
        self.ai_requests = deque()
        self.response_times = deque()
        self.ai_response_times = deque()

    def _cleanup(self, records, window):
        cutoff = time.time() - window

        while records and records[0][0] < cutoff:
            records.popleft()

    def record_server_error(self):
        with self.lock:
            self._cleanup(self.server_errors, 300)
            self.server_errors.append((time.time(), True))

    def record_rsvp_error(self):
        with self.lock:
            self._cleanup(self.rsvp_errors, 60)
            self.rsvp_errors.append((time.time(), True))

    def record_ai_request(self, success, response_time):
        with self.lock:
            now = time.time()
            self._cleanup(self.ai_requests, 600)
            self._cleanup(self.ai_response_times, 300)

            self.ai_requests.append((now, success))
            self.ai_response_times.append((now, response_time))

    def record_response_time(self, response_time):
        with self.lock:
            self._cleanup(self.response_times, 300)
            self.response_times.append((time.time(), response_time))

    def count_recent(self, records, seconds):
        with self.lock:
            now = time.time()
            return sum(
                1 for timestamp, _ in records
                if now - timestamp <= seconds
            )

    def get_server_error_count(self):
        with self.lock:
            self._cleanup(self.server_errors, 300)
            return len(self.server_errors)

    def get_rsvp_error_count(self):
        with self.lock:
            self._cleanup(self.rsvp_errors, 60)
            return len(self.rsvp_errors)

    def get_ai_failure_rate(self):
        with self.lock:
            self._cleanup(self.ai_requests, 600)

            if not self.ai_requests:
                return 0

            failures = sum(
                1 for _, success in self.ai_requests if not success
            )

            return failures / len(self.ai_requests) * 100

    def get_average_response_time(self, ai=False):
        with self.lock:
            records = (
                self.ai_response_times if ai
                else self.response_times
            )

            self._cleanup(records, 300)

            if not records:
                return 0

            return sum(
                value for _, value in records
            ) / len(records)


metrics = MonitoringMetrics()