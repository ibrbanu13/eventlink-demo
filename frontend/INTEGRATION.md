# EventLink frontend

Run npm ci, then npm run web from frontend. The app opens the API by default. Set EXPO_PUBLIC_API_URL in frontend/.env.local to the API origin without a trailing slash, then restart Expo. The web default is http://127.0.0.1:8000. Android emulator uses 10.0.2.2. Physical devices need a reachable server. Only the API address belongs in public configuration. Allow the Expo web origin and Authorization and Content-Type headers on the server.

## Integration contract

The main branch at f8c0feb includes the core routes but needs server changes below. The separate local validation server implements this contract for testing. It is not the deployed backend.

- GET /events/?skip=0&limit=100 and GET /clubs/ return arrays. Event dates include timezone offsets. Include confirmed_count and status (pending, approved, rejected). Include followed and status for clubs. Guests and students should receive only approved listings. Organizers should also see their own submissions and admins should see pending items.
- POST /users/ accepts name, email and password for student registration. POST /users/login accepts email and password and returns {access_token, user: {id, name, role}}. Trusted server roles are student, organizer and admin. POST /users/logout invalidates the session. Send HTTP 401 for expired sessions. Tokens stay in memory. Reloading signs out locally.
- Send Authorization: Bearer <token> on authenticated requests. The server must authorize every operation and check resource ownership. The client does not select roles.
- GET /rsvps/users/{user_id} returns the current student's records. POST /rsvps/events/{event_id} with user_id returns the confirmed RSVP. DELETE /rsvps/{id} returns the cancelled row. Return 409 for full events or duplicates. GET /rsvps/events/{event_id}/registrations supplies attendee names for the owner.
- POST /events/, PATCH and DELETE /events/{id}, POST /clubs/ retain the team payloads. POST and DELETE /clubs/{id}/follow change membership. PATCH /admin/events/{id} or /admin/clubs/{id} accepts {status: "approved"} or {status: "rejected"}.
- GET /ai/recommendations returns a list of event IDs. POST /ai/chat accepts {question} and returns {answer}. Verify inputs, results and access on the server. Keep provider keys and monitoring there.
- Return JSON for successful requests or 204 for actions without a body. Errors use the FastAPI detail field.

## Verification

Run npx tsc --noEmit and npx expo export -p web. For the local companion, use EXPO_PUBLIC_API_URL=http://127.0.0.1:8790 npm run web while the companion runs. Use test data only. Test with student, organizer and admin accounts. Submit an event, approve it, reserve it as a student, sign out and back in, verify Schedule, confirm the organizer sees the attendee, then cancel. Test a full event and verify no false confirmation.
