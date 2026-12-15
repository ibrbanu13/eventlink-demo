
# EventLink – AI Disclosure

## 1. Use of Artificial Intelligence

EventLink uses Artificial Intelligence (AI) to improve the student experience through event recommendations and an AI-powered chatbot.

## 2. AI Features

### 2.1 AI Event Recommendations

EventLink recommends upcoming events based on the categories of events a student has previously registered for (RSVP history).

The recommendation system:
- Analyzes previous RSVP activity.
- Identifies frequently selected event categories.
- Recommends relevant upcoming events.
- Excludes events the student has already registered for.

### 2.2 AI Chatbot

EventLink uses Google's Gemini API to answer student questions about available events.

The chatbot:
- Uses available event information as context.
- Answers questions about event titles, descriptions, categories, locations, and dates.
- Avoids intentionally generating event details that are not provided.
- Provides a fallback response if the AI service is unavailable.

## 3. Data and Privacy

- The Gemini API key is stored in the backend `.env` file.
- API credentials are not exposed in frontend code.
- The chatbot receives event information and the student's question to generate a response.
- The recommendation feature uses RSVP history to identify relevant event categories.

## 4. Limitations

- Recommendations depend on available RSVP history.
- Students without previous RSVP activity currently receive no recommendations.
- Chatbot responses depend on the availability of the Gemini API.
- AI-generated responses may not always be completely accurate.
- Database integration and end-to-end testing are pending.

## 5. Human Responsibility

AI features are designed to assist students, not replace official event information.

Students should verify important event details through the official EventLink event listings.

## 6. Transparency

EventLink informs users that AI is used for event recommendations and chatbot responses.

