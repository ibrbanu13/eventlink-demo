# EventLink

## About the Project

EventLink is a student-focused event management platform designed to connect university students with campus events and activities.

The platform provides a centralized space where students can discover university events, explore clubs, register for activities, and receive relevant event recommendations. It also integrates AI-powered assistance to make event discovery easier and more interactive.

EventLink is developed as part of the Introduction to Software Engineering course at ADA University.

## Key Features

- Event Discovery: Browse and explore university events.
- Event Registration: Register for events and manage participation.
- Club Management: Explore university clubs and their activities.
- AI-Powered Chatbot: Ask questions about upcoming events and receive contextual answers.
- Event Recommendations: Discover relevant future events based on confirmed and attended RSVP history.
- Monitoring and Alerting: Monitor backend health, database connectivity, errors, and response times.
- Telegram Alerts: Receive notifications when specified monitoring thresholds are exceeded.

## Functional Requirements

- Students can browse available events.
- Students can view event details, including descriptions, categories, locations, and dates.
- Students can register for events and manage their RSVPs.
- The system manages event registration records.
- Users can explore university clubs.
- The chatbot answers event-related questions using available upcoming event information.
- The system recommends relevant future events based on registration history.
- The system monitors backend health and database connectivity.
- The system records API and AI performance metrics.
- The monitoring system can send Telegram alerts when specified conditions are met.

## Non-Functional Requirements

- Usability: The platform aims to provide an accessible and intuitive user experience.
- Performance: API requests and event-related operations should be handled efficiently.
- Reliability: The system handles errors and provides appropriate fallback responses.
- Security: Sensitive credentials and configuration values are managed through environment variables.
- Maintainability: The project follows a modular structure to support future development.
- Scalability: The architecture is designed to support additional features and users.

## Technologies Used

- Python - Backend development.
- FastAPI - REST API development.
- PostgreSQL - Relational database management.
- SQLAlchemy - Database ORM.
- Expo React Native - Mobile application development.
- Google Gemini API - AI-powered chatbot functionality.
- Requests - HTTP communication with external services.
- Telegram Bot API - Monitoring notifications and alerts.
- Python Unittest - Automated testing.
- Render - Intended backend deployment platform.
- Vercel - Intended frontend deployment platform.
- Git and GitHub - Version control and team collaboration.

## AI Features

### AI-Powered Chatbot

EventLink integrates Google Gemini to provide an AI-powered event assistant.

The chatbot:

- Answers student questions using available event information.
- Provides relevant event details, including titles, dates, categories, and locations.
- Filters out past events before preparing the event context.
- Uses available event information to reduce unsupported or invented answers.
- Provides fallback responses when the AI service is unavailable or a request fails.

### Relative Date Interpretation

The chatbot uses Python to calculate date ranges for relative date questions.

Its date interpretation logic:

- Uses the `Asia/Baku` timezone.
- Identifies the correct next calendar month and year.
- Calculates the first and last dates of the next month.
- Provides Gemini with the calculated date range to avoid ambiguity.

This supports questions such as "What events are happening next month?", including when the next month falls in a different calendar year.

### Event Recommendation System

The recommendation system uses event categories and a student's RSVP history to identify relevant events.

Its current functionality:

- Uses confirmed and attended RSVP records to identify preferred event categories.
- Prioritizes categories based on the student's registration history.
- Excludes events the student has already registered for.
- Excludes past events.
- Returns relevant upcoming events when sufficient RSVP history is available.

## Monitoring and Alerting

EventLink includes a monitoring module designed to improve backend reliability and system visibility.

### Monitoring Capabilities

- Backend health checks.
- Database connectivity checks.
- Server error tracking.
- RSVP error tracking.
- API response-time monitoring.
- AI request success and failure monitoring.
- AI response-time tracking.
- Application logging.
- Telegram notifications for specified monitoring conditions.

### Alert Thresholds

The monitoring system checks the following conditions:

| Metric | Alert Condition |
|---|---|
| Backend health | 3 consecutive failed health checks |
| Database connectivity | Database connection failure |
| Server errors | More than 10 errors within 5 minutes |
| RSVP errors | 5 or more errors within 1 minute |
| AI failure rate | More than 10% within 10 minutes |
| AI response time | Average response time above 10 seconds |
| API response time | Average response time above 3 seconds within 5 minutes |

Telegram alerts are sent when the corresponding monitoring conditions are triggered. An alert cooldown helps prevent repeated notifications.

### Running the Monitoring Process

The monitoring process can be started separately from the FastAPI application:

```bash
python -m backend.app.monitoring.monitor
```

The monitoring process periodically checks backend health and database connectivity.

## Testing

Automated tests are implemented using Python's built-in `unittest` framework.

The test suite covers:

- AI chatbot responses.
- Chatbot fallback behavior when API requests fail.
- Exclusion of past events from chatbot context.
- Relative date calculations, including month and year transitions.
- Date context provided to the Gemini prompt.
- Event recommendation logic.
- Exclusion of registered and past events from recommendations.
- Chatbot API endpoint behavior.
- Chatbot request validation.
- Database health checks.
- Monitoring metrics.
- API response-time alert conditions.

To run the backend tests:

```bash
python -m unittest discover -s backend/tests -v
```

The latest local test run completed successfully with all 20 tests passing.

Note: Automated tests use mocks for external services where appropriate. A passing test suite does not by itself establish live Gemini service availability or deployment readiness.

## Team Contributions

### Banu Ibrahimli

- Backend development.
- Database integration.
- API functionality.

### Fatima Hasanzada

- AI-powered chatbot development.
- Event recommendation system.
- Monitoring and performance metrics.
- Backend health and database connectivity monitoring.
- Telegram alert integration.

### Zahra Ahmadova

- Frontend development.
- Mobile application interface.

## Project Structure

```text
EventLink/
|
|-- backend/
|   |-- app/
|   |   |-- ai/
|   |   |   |-- chatbot.py
|   |   |   |-- recommendations.py
|   |   |
|   |   |-- database/
|   |   |   |-- models/
|   |   |   |-- base.py
|   |   |   |-- connection.py
|   |   |
|   |   |-- monitoring/
|   |   |   |-- alerts.py
|   |   |   |-- health_check.py
|   |   |   |-- logger.py
|   |   |   |-- metrics.py
|   |   |   |-- monitor.py
|   |   |   |-- telegram_alerts.py
|   |   |
|   |   |-- routers/
|   |   |-- schemas/
|   |   |-- main.py
|   |
|   |-- tests/
|   |   |-- test_ai.py
|   |   |-- test_chatbot_api.py
|   |   |-- test_database_health.py
|   |   |-- test_monitoring.py
|   |
|   |-- requirements.txt
|
|-- frontend/
|-- database/
|-- README.md
|-- .gitignore
```

## Installation

Make sure Python is installed on your system.

Install the backend dependencies using:

```bash
python -m pip install -r backend/requirements.txt
```

## Environment Configuration

The backend uses environment variables for database connections and external service credentials.

Configure the following variables in a local `.env` file:

| Variable | Description |
|---|---|
| `DATABASE_URL` | PostgreSQL database connection URL |
| `DATABASE_URL_UNPOOLED` | Optional unpooled PostgreSQL connection URL, depending on deployment configuration |
| `GEMINI_API_KEY` | Google Gemini API key |
| `TELEGRAM_BOT_TOKEN` | Telegram bot authentication token |
| `TELEGRAM_CHAT_ID` | Telegram chat or channel identifier for monitoring alerts |

Make sure the required values are configured before running the backend and its external integrations.

Never commit `.env` files or expose API keys, bot tokens, or database credentials in the repository.

## Deployment

The project's intended deployment platforms are:

- Backend: Render.
- Frontend: Vercel.

Deployment URLs can be added once deployment is finalized.

## Future Improvements

- Expand personalized recommendations by incorporating explicitly defined student interests.
- Extend authentication and failed-login monitoring.
- Improve event discovery and filtering capabilities.
- Enhance chatbot capabilities and response accuracy.
- Expand monitoring and alerting functionality.
- Improve overall platform usability and performance.

---

Developed by the EventLink team at ADA University.