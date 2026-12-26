# EventLink

## About the Project

EventLink is a student-focused event management platform designed to connect university students with campus events and activities.

The platform provides a centralized space where students can discover events, explore university clubs, register for activities, and receive relevant event recommendations. It also integrates AI-powered assistance to make event discovery easier and more interactive.

## Live Demo

- **Frontend:** https://eventlink-demo-frontend.vercel.app/
- **Backend API:** https://eventlink-api-6nmm.onrender.com
- **API documentation (Swagger):** https://eventlink-api-6nmm.onrender.com/docs

## Key Features

- **Event Discovery:** Browse and explore available university events
- **Event Management:** Create, edit, and manage events according to user permissions
- **Event Registration:** Register for events and manage participation
- **Club Management:** Explore university clubs and their activities
- **Role-Based Access:** Supports student, organizer, and administrator roles with different permissions
- **Organizer Applications:** Users can apply for organizer access through the sign up page, subject to administrator approval
- **AI-Powered Chatbot:** Ask questions about available events and receive contextual answers
- **Event Recommendations:** Discover relevant events based on registration history and interests
- **Monitoring and Alerting:** Track system activity, monitor performance, and detect errors
- **Telegram Alerts:** Receive notifications when important monitoring conditions are triggered

## Technologies Used

### Backend
- **Python** – Backend development
- **FastAPI** – REST API development
- **SQLAlchemy** – Database ORM
- **Requests** – HTTP communication with external services

### Frontend
- **React Native** – User interface development
- **Expo** – Frontend framework and web application build

### Database
- **PostgreSQL** – Relational database
- **Neon** – Cloud database hosting

### AI
- **Google Gemini API** – AI-powered chatbot and event assistance

### Monitoring and Alerting
- **Python Logging** – Application logging and error tracking
- **Telegram Bot API** – Automated monitoring alerts

### Testing
- **Python `unittest`** – Automated backend testing

### Deployment and Hosting
- **Render** – Backend deployment and hosting
- **Vercel** – Frontend deployment and hosting

### Version Control and Collaboration
- **Git** – Version control
- **GitHub** – Source code hosting and team collaboration

## Backend and API

The backend is built with FastAPI and provides REST API endpoints for the application's core functionality.

Its main capabilities include:

- **Authentication:** User registration, login, and authenticated API access.
- **Role-Based Authorization:** Different permissions for students, organizers, and administrators.
- **Event Management:** Event creation, retrieval, updating, deletion, searching, and filtering.
- **Club Management:** Club creation, editing, deletion, and following, with ownership-based permissions.
- **RSVP Management:** Event registration, cancellation, capacity handling, and attendee management.
- **Organizer Applications:** Submission and administrative approval or rejection of organizer applications.
- **Database Integration:** PostgreSQL database operations managed through SQLAlchemy.

## Frontend

The frontend is developed using React Native and Expo, with support for web deployment.

The interface provides:

- **Discover:** Browse upcoming events and explore available activities.
- **Schedule:** View and manage event registrations.
- **For You:** Explore personalized event recommendations.
- **Clubs:** Browse university clubs and follow clubs of interest.
- **Manage:** Access event and club management functionality according to user permissions.
- **Administrative Review:** Review organizer applications and access administrative functionality.

The frontend communicates with the backend through its REST API.

## AI Features

### AI-Powered Chatbot

EventLink integrates Google Gemini to provide an AI-powered event assistant.

The chatbot:
- Answers student questions using available event information.
- Provides relevant event details, including titles, dates, categories, and locations.
- Avoids inventing unavailable event information.
- Provides fallback responses when API requests fail.

### Event Recommendation System

The recommendation system:
- Uses event categories and registration history.
- Excludes events the student has already registered for.
- Excludes past events.
- Returns relevant future events when sufficient registration history is available.

## Monitoring and Alerting

EventLink includes a monitoring module designed to improve backend reliability and system visibility.

Its capabilities include:
- Backend health checks.
- AI request performance tracking.
- AI request success and failure monitoring.
- RSVP error tracking.
- Server error monitoring.
- Logging of relevant system activities.
- Telegram notifications for specified monitoring conditions.

## Testing

Automated tests are implemented using Python's built-in `unittest` framework.

The tests cover:
- AI chatbot responses.
- Chatbot fallback behavior when API requests fail.
- Relative date calculations, including month and year transitions.
- Date context provided to the Gemini prompt.
- Event recommendation logic.
- Exclusion of registered and past events.
- Backend health checks.
- Monitoring metrics.

To run the backend tests:

```bash
cd backend
python -m unittest discover -s tests -v
```

## Deployment and Configuration

EventLink is deployed using:

- _Vercel_ for the frontend.
- _Render_ for the backend.
- _Neon_ for the hosted PostgreSQL database.

The frontend communicates with the deployed backend API. Environment variables and external service credentials are configured privately through the respective deployment platforms.

The backend uses the following environment variables:

| Variable | Description |
| --- | --- |
| DATABASE_URL | PostgreSQL database connection URL |
| GEMINI_API_KEY | Google Gemini API key |
| TELEGRAM_BOT_TOKEN | Telegram bot authentication token |

## Team Contributions

### Banu Ibrahimli
- Backend development
- Database integration
- API functionality

### Fatima Hasanzada
- AI-powered chatbot development
- Event recommendation system
- Monitoring and performance metrics
- Telegram alert integration

### Zahra Ahmadova
- Frontend development
- Mobile application interface