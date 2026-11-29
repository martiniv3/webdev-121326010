CREATE TABLE registrations (id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), event_id TEXT NOT NULL REFERENCES events(id) ON DELETE CASCADE, created_at TEXT NOT NULL, UNIQUE(user_id,event_id));
CREATE INDEX registrations_event ON registrations(event_id);
CREATE INDEX events_start ON events(starts_at);
