
# EventLink – Monitoring Documentation

## 1. Overview
EventLink monitoring tracks backend errors, RSVP failures, AI performance and backend availability. It uses logging, metrics and threshold-based alerts.

## 2. Monitored Metrics

| Category | Metric | Threshold |
|---|---|---|
| System | Server errors (5 minutes) | > 10 |
| Business | Failed RSVP requests (1 minute) | >= 5 |
| AI | AI failure rate (10 minutes) | > 10% |
| AI | Average AI response time (5 minutes) | > 10 seconds |

## 3. Alert Mechanism
- Alerts are triggered when configured thresholds are exceeded.
- Alert messages include metric name, current value and threshold.
- A 5-minute cooldown prevents repeated alerts.
- Alert threshold detection was successfully tested.

## 4. Logging
- INFO, WARNING and ERROR levels are used.
- Logs are written to the console and rotating log files.
- Maximum log file size: 1 MB.
- Backup files: 3.

## 5. Response Steps
- Server errors: Check backend logs and recent failures.
- RSVP failures: Check RSVP endpoints and database connectivity.
- AI failures: Check Gemini API configuration and error logs.
- Slow AI responses: Review API response times and optimize requests.
- Backend downtime: Check the backend process and health endpoint.

## 6. Current Limitations
- Metrics are stored in memory.
- Database integration is pending.
- Telegram credentials are not configured.
- Live Telegram alert delivery has not been tested.
- Monitoring requires the backend application to be running.
