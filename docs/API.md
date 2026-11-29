# REST API

JSON. Session cookie `session`, opaque token. All POST/PATCH/DELETE require `X-ClubEvents: 1`; if browser Origin is sent it must equal BASE_URL. No cross-origin CORS. `Content-Type: application/json` for JSON bodies. Errors: `{"message":"Четим текст."}`. Session required except health, me and sign-in. No public password signup; local accounts are provisioned by trusted operator.

| Method | Path | Success | Access / data |
|---|---|---|---|
| GET | /health | 200 | DB check, 503 if unavailable |
| GET | /api/me | 200 | user or null; google enabled flag |
| POST | /api/login | 200 | email,password; sets session cookie |
| POST | /api/logout | 204 | clears/revokes current session |
| GET | /auth/google | 302 | start OAuth |
| GET | /auth/google/callback | 302 | callback; session or error redirect |
| GET | /api/clubs | 200 | authenticated; club names and owners |
| GET | /api/events | 200 | authenticated; future events, free, registration_id |
| GET | /api/registrations | 200 | current user's registrations only |
| POST | /api/events/{id}/register | 201 | no body; 409 duplicate/full/past |
| DELETE | /api/registrations/{id} | 204 | owner; 403 nonowner |
| GET | /api/organizer/events | 200 | organizer's own events |
| POST | /api/events | 201 | organizer; body below |
| PATCH | /api/events/{id} | 200 | owner; complete mutable fields |
| DELETE | /api/events/{id} | 204 | owner; cascade registrations |
| GET | /api/events/{id}/attendees | 200 | owner; name,email list |
| POST | /api/model/draft | 200 | organizer; description; validated draft or fallback |

Create body:
```json
{"club_id":"UUID from /api/clubs","title":"Workshop","summary":"An introduction","location":"Sofia","starts_at":"2099-01-01T12:00:00+02:00","capacity":20,"tags":["Технологии"]}
```
PATCH does not change club ID. For invalid body 422, missing session 401, nonowner 403, missing resource 404, domain conflict 409, rate limit 429, temporary error 500/503. Model fallback intentionally returns 200 and source=fallback so the user can still submit manually. 

## Data model
- users (id, email UNIQUE, name, password_hash, role, google_sub UNIQUE)
- clubs (id, name, description, owner_id → users)
- events (id, club_id → clubs, owner_id → users, title, summary, location, starts_at UTC, capacity, tags JSON text)
- registrations (id, user_id → users, event_id → events, created_at, UNIQUE(user_id,event_id))
- sessions (token_hash, user_id, expires_at)
- oauth_states (state_hash, verifier, expires_at)
- schema_migrations (version)

Relationship: users 1:N clubs; clubs 1:N events; users 1:N owned events; users N:M events through registrations; users 1:N sessions. All ids are UUID text, timestamps UTC ISO strings to support SQLite and PostgreSQL. Foreign key and unique constraints plus transactional capacity rule.
