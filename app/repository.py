"""Named SQL operations. The service owns decisions; the repository owns queries."""

class Repository:

    def __init__(self, q):
        self.q = q

    def user_by_email(self, email, locked=False):
        return (self.q.locked if locked else self.q.one)('SELECT * FROM users WHERE email=?', (email,))

    def user_by_google(self, sub):
        return self.q.one('SELECT * FROM users WHERE google_sub=?', (sub,))

    def link_google(self, user_id, sub):
        self.q.run('UPDATE users SET google_sub=? WHERE id=?', (sub, user_id))

    def insert_user(self, user, password=None, sub=None):
        self.q.run('INSERT INTO users(id,email,name,password_hash,role,google_sub) VALUES (?,?,?,?,?,?)', (user['id'], user['email'], user['name'], password, user['role'], sub))

    def insert_club(self, cid, name, description, owner):
        self.q.run('INSERT INTO clubs VALUES (?,?,?,?)', (cid, name, description, owner))

    def prune_sessions(self, ts):
        self.q.run('DELETE FROM sessions WHERE expires_at<=?', (ts,))

    def insert_session(self, token_hash, user_id, expires):
        self.q.run('INSERT INTO sessions VALUES (?,?,?)', (token_hash, user_id, expires))

    def session(self, token_hash, ts):
        return self.q.one('SELECT u.id,u.email,u.name,u.role FROM sessions s JOIN users u ON u.id=s.user_id WHERE s.token_hash=? AND s.expires_at>?', (token_hash, ts))

    def delete_session(self, token_hash):
        self.q.run('DELETE FROM sessions WHERE token_hash=?', (token_hash,))

    def clubs(self):
        return self.q.all('SELECT id,name,description,owner_id FROM clubs ORDER BY name')

    def club(self, cid):
        return self.q.one('SELECT * FROM clubs WHERE id=?', (cid,))

    def upcoming(self, user_id, ts):
        return self.q.all('SELECT e.*, c.name AS club_name, (SELECT COUNT(*) FROM registrations r WHERE r.event_id=e.id) AS registered, (SELECT r.id FROM registrations r WHERE r.event_id=e.id AND r.user_id=?) AS registration_id FROM events e JOIN clubs c ON c.id=e.club_id WHERE e.starts_at>? ORDER BY e.starts_at,e.id', (user_id, ts))

    def own_events(self, user_id):
        return self.q.all('SELECT e.*,c.name AS club_name,(SELECT COUNT(*) FROM registrations r WHERE r.event_id=e.id) AS registered FROM events e JOIN clubs c ON c.id=e.club_id WHERE e.owner_id=? ORDER BY e.starts_at', (user_id,))

    def registrations(self, user_id):
        return self.q.all('SELECT r.id,r.event_id,e.title,e.starts_at,e.location,c.name AS club_name FROM registrations r JOIN events e ON e.id=r.event_id JOIN clubs c ON c.id=e.club_id WHERE r.user_id=? ORDER BY e.starts_at', (user_id,))

    def lock_event(self, eid):
        return self.q.locked('SELECT * FROM events WHERE id=?', (eid,))

    def find_registration(self, user_id, eid):
        return self.q.one('SELECT id FROM registrations WHERE user_id=? AND event_id=?', (user_id, eid))

    def registration_count(self, eid):
        return self.q.one('SELECT COUNT(*) AS n FROM registrations WHERE event_id=?', (eid,))['n']

    def insert_registration(self, rid, user_id, eid, ts):
        self.q.run('INSERT INTO registrations VALUES (?,?,?,?)', (rid, user_id, eid, ts))

    def lock_registration(self, rid):
        return self.q.locked('SELECT * FROM registrations WHERE id=?', (rid,))

    def delete_registration(self, rid):
        self.q.run('DELETE FROM registrations WHERE id=?', (rid,))

    def insert_event(self, eid, cid, owner, fields):
        self.q.run('INSERT INTO events(id,club_id,owner_id,title,summary,location,starts_at,capacity,tags) VALUES (?,?,?,?,?,?,?,?,?)', (eid, cid, owner, *fields))

    def update_event(self, eid, fields):
        self.q.run('UPDATE events SET title=?,summary=?,location=?,starts_at=?,capacity=?,tags=? WHERE id=?', (*fields, eid))

    def delete_event(self, eid):
        self.q.run('DELETE FROM events WHERE id=?', (eid,))

    def attendees(self, eid):
        return self.q.all('SELECT u.name,u.email FROM registrations r JOIN users u ON u.id=r.user_id WHERE r.event_id=? ORDER BY u.name', (eid,))

    def event_count(self):
        return self.q.one('SELECT COUNT(*) AS n FROM events')['n']

    def prune_oauth(self, ts):
        self.q.run('DELETE FROM oauth_states WHERE expires_at<=?', (ts,))

    def insert_oauth(self, state_hash, verifier, expires):
        self.q.run('INSERT INTO oauth_states VALUES (?,?,?)', (state_hash, verifier, expires))

    def lock_oauth(self, state_hash):
        return self.q.locked('SELECT * FROM oauth_states WHERE state_hash=?', (state_hash,))

    def delete_oauth(self, state_hash):
        self.q.run('DELETE FROM oauth_states WHERE state_hash=?', (state_hash,))

    def lock_identity(self):
        if self.q.pg:
            self.q.run('SELECT pg_advisory_xact_lock(613783)')
