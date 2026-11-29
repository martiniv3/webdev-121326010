"""Google authorization code with state, PKCE and verified UserInfo."""
import base64, hashlib, json, secrets, time, urllib.parse, urllib.request
from .services import digest, Problem
from .repository import Repository

class OAuth:

    def __init__(self, db, client_id='', secret='', base='http://localhost:3000', request=None):
        self.db, self.client_id, self.secret, self.base = (db, client_id, secret, base.rstrip('/'))
        self.request = request or self.fetch

    @property
    def enabled(self):
        return bool(self.client_id and self.secret)

    @property
    def callback(self):
        return self.base + '/auth/google/callback'

    def begin(self):
        if not self.enabled:
            raise Problem(503, 'Входът с Google не е настроен.')
        state = secrets.token_urlsafe(32)
        verifier = secrets.token_urlsafe(64)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip('=')
        with self.db.transaction() as q:
            Repository(q).prune_oauth(int(time.time()))
            Repository(q).insert_oauth(digest(state), verifier, int(time.time()) + 600)
        url = 'https://accounts.google.com/o/oauth2/v2/auth?' + urllib.parse.urlencode({'client_id': self.client_id, 'redirect_uri': self.callback, 'response_type': 'code', 'scope': 'openid email profile', 'state': state, 'code_challenge': challenge, 'code_challenge_method': 'S256', 'prompt': 'select_account'})
        return (state, url)

    def finish(self, state, cookie_state, code):
        if not self.enabled or not state or (not cookie_state) or (not secrets.compare_digest(state, cookie_state)) or (not code):
            raise Problem(400, 'Невалидна Google сесия. Опитайте отново.')
        with self.db.transaction() as q:
            row = Repository(q).lock_oauth(digest(state))
            if not row or row['expires_at'] <= int(time.time()):
                raise Problem(400, 'Google сесията е изтекла.')
            Repository(q).delete_oauth(digest(state))
        try:
            tokens = self.request('https://oauth2.googleapis.com/token', {'code': code, 'client_id': self.client_id, 'client_secret': self.secret, 'redirect_uri': self.callback, 'grant_type': 'authorization_code', 'code_verifier': row['verifier']})
            return self.request('https://openidconnect.googleapis.com/v1/userinfo', token=tokens['access_token'])
        except Exception:
            raise Problem(502, 'Google входът временно не е достъпен.')

    def fetch(self, url, data=None, token=None):
        headers = {'Accept': 'application/json'}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        if data:
            headers['Content-Type'] = 'application/x-www-form-urlencoded'
        req = urllib.request.Request(url, data=urllib.parse.urlencode(data).encode() if data else None, headers=headers)
        with urllib.request.urlopen(req, timeout=8) as res:
            return json.load(res)
