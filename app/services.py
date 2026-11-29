"""Business rules shared by REST and MCP. No HTTP request objects here."""
import hashlib, hmac, secrets, re, json, time
from datetime import datetime, timezone
from uuid import uuid4
from .repository import Repository
TAGS = ['Технологии', 'Кариерно развитие', 'Култура', 'Спорт', 'Доброволчество', 'Общност']

class Problem(Exception):

    def __init__(self, status, message):
        self.status, self.message = (status, message)
        super().__init__(message)

def uid():
    return str(uuid4())

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def password_hash(password):
    salt = secrets.token_hex(16)
    value = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return salt + ':' + value

def verify_password(password, stored):
    if not stored:
        return False
    salt, expected = stored.split(':')
    actual = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return hmac.compare_digest(actual, expected)

def text(value, label, limit, minimum=1):
    if not isinstance(value, str) or not minimum <= len(value.strip()) <= limit:
        raise Problem(422, f'Полето „{label}“ трябва да е между {minimum} и {limit} знака.')
    return value.strip()

def email_value(value):
    value = text(value, 'Имейл', 254).lower()
    if not re.fullmatch('[^\\s@]+@[^\\s@]+\\.[^\\s@]+', value):
        raise Problem(422, 'Въведете валиден имейл.')
    return value

def require(user):
    if not user:
        raise Problem(401, 'Влезте в профила си.')
    return user

def organizer(user):
    if require(user)['role'] != 'organizer':
        raise Problem(403, 'Само организатор има право на това действие.')

def public_user(row):
    return {k: row[k] for k in ('id', 'email', 'name', 'role')}

class Services:

    def __init__(self, db):
        self.db = db

    def login(self, data):
        email = email_value(data.get('email'))
        pw = text(data.get('password'), 'Парола', 128)
        with self.db.transaction() as q:
            row = Repository(q).user_by_email(email)
        if not row or not verify_password(pw, row['password_hash']):
            raise Problem(401, 'Грешен имейл или парола.')
        return public_user(row)

    def google_user(self, profile):
        if profile.get('email_verified') is not True:
            raise Problem(403, 'Google не е потвърдил имейла.')
        email = email_value(profile.get('email'))
        sub = text(profile.get('sub'), 'Google ID', 255)
        name = text(profile.get('name') or email, 'Име', 254)
        with self.db.transaction() as q:
            # Local accounts are provisioned by a trusted operator who verifies email ownership.
            Repository(q).lock_identity()
            row = Repository(q).user_by_google(sub)
            if row:
                return public_user(row)
            row = Repository(q).user_by_email(email, locked=True)
            if row:
                if row['google_sub'] and row['google_sub'] != sub:
                    raise Problem(409, 'Имейлът е свързан с друг Google профил.')
                Repository(q).link_google(row['id'], sub)
                return public_user(row)
            new = {'id': uid(), 'email': email, 'name': name, 'role': 'member'}
            Repository(q).insert_user(new, sub=sub)
            return new

    def issue(self, user):
        token = secrets.token_urlsafe(32)
        with self.db.transaction() as q:
            Repository(q).prune_sessions(int(time.time()))
            Repository(q).insert_session(digest(token), require(user)['id'], int(time.time()) + 86400)
        return token

    def session(self, token):
        if not token:
            return None
        with self.db.transaction() as q:
            return Repository(q).session(digest(token), int(time.time()))

    def logout(self, token):
        if token:
            with self.db.transaction() as q:
                Repository(q).delete_session(digest(token))

    def clubs(self, user):
        require(user)
        with self.db.transaction() as q:
            return Repository(q).clubs()

    def events(self, user):
        require(user)
        with self.db.transaction() as q:
            rows = Repository(q).upcoming(user['id'], now())
        return [self.event_dto(r) for r in rows]

    def event_dto(self, row):
        result = {key: row[key] for key in ('id', 'club_id', 'club_name', 'title', 'summary', 'location', 'starts_at', 'capacity', 'registered')}
        result['tags'] = json.loads(row['tags'])
        result['free'] = row['capacity'] - row['registered']
        result['registration_id'] = row.get('registration_id')
        return result

    def own_events(self, user):
        organizer(user)
        with self.db.transaction() as q:
            rows = Repository(q).own_events(user['id'])
        return [self.event_dto(r) for r in rows]

    def registrations(self, user):
        require(user)
        with self.db.transaction() as q:
            return Repository(q).registrations(user['id'])

    def register(self, user, event_id):
        require(user)
        with self.db.transaction() as q:
            # Lock before checking count; concurrent requests cannot claim the same last place.
            event = Repository(q).lock_event(event_id)
            if not event:
                raise Problem(404, 'Събитието не съществува.')
            if event['starts_at'] <= now():
                raise Problem(409, 'Събитието вече е започнало.')
            if Repository(q).find_registration(user['id'], event_id):
                raise Problem(409, 'Вече сте записани за това събитие.')
            count = Repository(q).registration_count(event_id)
            if count >= event['capacity']:
                raise Problem(409, 'Няма свободни места.')
            rid = uid()
            Repository(q).insert_registration(rid, user['id'], event_id, now())
            return {'id': rid, 'event_id': event_id}

    def cancel(self, user, rid):
        require(user)
        with self.db.transaction() as q:
            row = Repository(q).lock_registration(rid)
            if not row:
                raise Problem(404, 'Записването не съществува.')
            if row['user_id'] != user['id']:
                raise Problem(403, 'Можете да отмените само свое записване.')
            Repository(q).delete_registration(rid)

    def event_fields(self, data):
        title = text(data.get('title'), 'Заглавие', 100)
        summary = text(data.get('summary'), 'Описание', 1000)
        location = text(data.get('location'), 'Място', 150)
        try:
            dt = datetime.fromisoformat(data.get('starts_at', ''))
            if dt.tzinfo is None:
                raise ValueError()
            dt = dt.astimezone(timezone.utc).isoformat(timespec='seconds')
        except (TypeError, ValueError):
            raise Problem(422, 'Въведете валидна дата с часова зона.')
        if dt <= now():
            raise Problem(422, 'Датата трябва да е в бъдещето.')
        cap = data.get('capacity')
        tags = data.get('tags', [])
        if type(cap) is not int or not 1 <= cap <= 500:
            raise Problem(422, 'Местата трябва да са от 1 до 500.')
        if not isinstance(tags, list) or len(tags) > 3 or any((t not in TAGS for t in tags)):
            raise Problem(422, 'Изберете до три допустими етикета.')
        return (title, summary, location, dt, cap, json.dumps(tags, ensure_ascii=False))

    def create_event(self, user, data):
        organizer(user)
        fields = self.event_fields(data)
        cid = data.get('club_id')
        with self.db.transaction() as q:
            club = Repository(q).club(cid)
            if not club:
                raise Problem(404, 'Клубът не съществува.')
            if club['owner_id'] != user['id']:
                raise Problem(403, 'Този клуб не е ваш.')
            eid = uid()
            Repository(q).insert_event(eid, cid, user['id'], fields)
            return {'id': eid}

    def owned(self, q, user, eid):
        organizer(user)
        row = Repository(q).lock_event(eid)
        if not row:
            raise Problem(404, 'Събитието не съществува.')
        if row['owner_id'] != user['id']:
            raise Problem(403, 'Събитието не е ваше.')
        return row

    def update_event(self, user, eid, data):
        with self.db.transaction() as q:
            self.owned(q, user, eid)
            fields = self.event_fields(data)
            if fields[4] < Repository(q).registration_count(eid):
                raise Problem(409, 'Местата са по-малко от вече записаните участници.')
            Repository(q).update_event(eid, fields)
            return {'id': eid}

    def delete_event(self, user, eid):
        with self.db.transaction() as q:
            self.owned(q, user, eid)
            Repository(q).delete_event(eid)

    def attendees(self, user, eid):
        with self.db.transaction() as q:
            self.owned(q, user, eid)
            return Repository(q).attendees(eid)
