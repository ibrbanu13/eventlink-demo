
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

    def record_server_error(self):
        with self.lock:
            self.server_errors.append(time.time())

    def record_rsvp_error(self):
        with self.lock:
            self.rsvp_errors.append(time.time())

    def record_ai_request(self, success, response_time):
        with self.lock:
            self.ai_requests.append((time.time(), success))
            self.ai_response_times.append((time.time(), response_time))

    def record_response_time(self, response_time):
        with self.lock:
            self.response_times.append((time.time(), response_time))

    def count_recent(self, records, seconds):
        now = time.time()
        return sum(1 for timestamp in records if now - timestamp <= seconds)

    def get_server_error_count(self):
        with self.lock:
            return self.count_recent(self.server_errors, 300)

    def get_rsvp_error_count(self):
        with self.lock:
            return self.count_recent(self.rsvp_errors, 60)

    def get_ai_failure_rate(self):
        with self.lock:
            now = time.time()
            recent = [
                success for timestamp, success in self.ai_requests
                if now - timestamp <= 600
            ]

            if not recent:
                return 0

            failures = recent.count(False)
            return failures / len(recent) * 100

    def get_average_response_time(self, ai=False):
        with self.lock:
            records = self.ai_response_times if ai else self.response_times
            now = time.time()
            recent = [
                value for timestamp, value in records
                if now - timestamp <= 300
            ]

            if not recent:
                return 0

            return sum(recent) / len(recent)


metrics = MonitoringMetrics()
