"""HTTP transport: parsing, cookies, status codes and static assets."""
import json, logging, re, time, threading, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlsplit, parse_qs
from .db import ROOT, Database
from .services import Services, Problem
from .oauth import OAuth
from .model import draft, gemini
from .config import config
ASSETS = {'/': ('index.html', 'text/html; charset=utf-8'), '/login': ('index.html', 'text/html; charset=utf-8'), '/events': ('index.html', 'text/html; charset=utf-8'), '/registrations': ('index.html', 'text/html; charset=utf-8'), '/organizer': ('index.html', 'text/html; charset=utf-8'), '/style.css': ('style.css', 'text/css; charset=utf-8'), '/app.js': ('app.js', 'application/javascript; charset=utf-8')}

class Application:

    def __init__(self, settings, model_client=gemini):
        self.settings = settings
        self.db = Database(settings['db'])
        self.db.migrate()
        self.services = Services(self.db)
        self.oauth = OAuth(self.db, settings.get('google_id', ''), settings.get('google_secret', ''), settings['base'])
        self.model_client = model_client
        self.attempts = {}
        self.lock = threading.Lock()

    def throttle(self, key, max_count):
        t = time.monotonic()
        with self.lock:
            if len(self.attempts) > 5000:
                self.attempts = {k: v for k, v in self.attempts.items() if v[0] > t - 60}
            start, count = self.attempts.get(key, (t, 0))
            if t - start >= 60:
                start, count = (t, 0)
            if count >= max_count:
                raise Problem(429, 'Твърде много заявки. Опитайте след минута.')
            self.attempts[key] = (start, count + 1)

    def server(self, host='127.0.0.1', port=0):
        app = self

        class Handler(BaseHTTPRequestHandler):

            def log_message(self, format, *args):
                logging.info('%s %s', self.command, urlsplit(self.path).path)

            def cookie(self, name):
                jar = SimpleCookie()
                try:
                    jar.load(self.headers.get('Cookie', ''))
                except Exception:
                    return ''
                return jar[name].value if name in jar else ''

            def cookie_header(self, name, value, max_age=86400):
                return f'{name}={value}; Path=/; HttpOnly; SameSite=Lax; Max-Age={max_age}' + ('; Secure' if app.settings['production'] else '')

            def reply(self, status, body=None, ctype='application/json; charset=utf-8', headers=()):
                if body is None:
                    raw = b''
                elif isinstance(body, bytes):
                    raw = body
                else:
                    raw = json.dumps(body, ensure_ascii=False).encode()
                self.send_response(status)
                self.send_header('Content-Type', ctype)
                self.send_header('Content-Length', str(len(raw)))
                self.send_header('Cache-Control', 'no-store')
                self.send_header('X-Content-Type-Options', 'nosniff')
                self.send_header('Referrer-Policy', 'no-referrer')
                self.send_header('X-Frame-Options', 'DENY')
                self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
                if app.settings['production']:
                    self.send_header('Strict-Transport-Security', 'max-age=31536000')
                for k, v in headers:
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(raw)

            def data(self):
                try:
                    size = int(self.headers.get('Content-Length', '0'))
                except ValueError:
                    raise Problem(400, 'Невалидна заявка.')
                if not 0 < size <= 32768:
                    raise Problem(413, 'Невалиден размер на заявката.')
                if self.headers.get_content_type() != 'application/json':
                    raise Problem(415, 'Използвайте JSON.')
                try:
                    result = json.loads(self.rfile.read(size))
                except (ValueError, UnicodeError):
                    raise Problem(400, 'Невалиден JSON.')
                if not isinstance(result, dict):
                    raise Problem(422, 'Очаква се JSON обект.')
                return result

            def dispatch(self):
                try:
                    self.route()
                except Problem as ex:
                    self.reply(ex.status, {'message': ex.message})
                except (BrokenPipeError, ConnectionResetError):
                    pass
                except Exception:
                    logging.error('Request failed (%s)', urlsplit(self.path).path)
                    self.reply(500, {'message': 'Възникна проблем. Опитайте отново по-късно.'})
            do_GET = do_POST = do_PATCH = do_DELETE = dispatch

            def route(self):
                p = urlsplit(self.path)
                path = p.path
                method = self.command
                s = app.services
                if method == 'GET' and path in ASSETS:
                    f, ctype = ASSETS[path]
                    return self.reply(200, (ROOT / 'public' / f).read_bytes(), ctype)
                if method == 'GET' and path == '/health':
                    try:
                        with app.db.transaction() as q:
                            q.one('SELECT 1 AS ok')
                        return self.reply(200, {'status': 'ok', 'db': 'ok'})
                    except Exception:
                        return self.reply(503, {'status': 'error', 'db': 'unavailable'})
                if method in ('POST', 'PATCH', 'DELETE'):
                    origin = self.headers.get('Origin')
                    port = app.settings.get('port', 3000)
                    codespace = os.getenv('CODESPACE_NAME', '')
                    domain = os.getenv('GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN', '')
                    proxy_origin = (
                        not app.settings['production']
                        and os.getenv('CODESPACES') == 'true'
                        and bool(codespace and domain)
                        and app.settings['base'] == f'https://{codespace}-{port}.{domain}'
                        and self.headers.get('Sec-Fetch-Site') == 'same-origin'
                        and origin in (f'http://localhost:{port}', f'https://localhost:{port}')
                    )
                    if origin and origin != app.settings['base'] and not proxy_origin:
                        logging.warning('CSRF origin=%r expected=%r fetch-site=%r', origin, app.settings['base'], self.headers.get('Sec-Fetch-Site'))
                        raise Problem(403, 'Заявката е от непозволен сайт.')
                    if self.headers.get('Sec-Fetch-Site') == 'cross-site':
                        raise Problem(403, 'Заявката е от непозволен сайт.')
                    if self.headers.get('X-ClubEvents') != '1':
                        raise Problem(403, 'Липсва защитна заглавна част.')
                token = self.cookie('session')
                user = s.session(token)
                if method == 'GET' and path == '/api/me':
                    return self.reply(200, {'user': user, 'google': app.oauth.enabled})
                if method == 'POST' and path == '/api/login':
                    app.throttle('login:' + self.client_address[0], 15)
                    user = s.login(self.data())
                    s.logout(token)
                    return self.reply(200, {'user': user}, headers=[('Set-Cookie', self.cookie_header('session', s.issue(user)))])
                if method == 'POST' and path == '/api/logout':
                    s.logout(token)
                    return self.reply(204, headers=[('Set-Cookie', self.cookie_header('session', '', 0))])
                if method == 'GET' and path == '/auth/google':
                    state, url = app.oauth.begin()
                    return self.reply(302, headers=[('Location', url), ('Set-Cookie', self.cookie_header('oauth_state', state, 600))])
                if method == 'GET' and path == '/auth/google/callback':
                    params = parse_qs(p.query)
                    try:
                        profile = app.oauth.finish(params.get('state', [''])[0], self.cookie('oauth_state'), params.get('code', [''])[0])
                        user = s.google_user(profile)
                        s.logout(token)
                        return self.reply(302, headers=[('Location', '/events'), ('Set-Cookie', self.cookie_header('session', s.issue(user))), ('Set-Cookie', self.cookie_header('oauth_state', '', 0))])
                    except Problem:
                        return self.reply(302, headers=[('Location', '/login?google_error=1'), ('Set-Cookie', self.cookie_header('oauth_state', '', 0))])
                if method == 'GET' and path == '/api/events':
                    return self.reply(200, s.events(user))
                if method == 'GET' and path == '/api/clubs':
                    return self.reply(200, s.clubs(user))
                if method == 'GET' and path == '/api/registrations':
                    return self.reply(200, s.registrations(user))
                if method == 'GET' and path == '/api/organizer/events':
                    return self.reply(200, s.own_events(user))
                if method == 'POST' and path == '/api/events':
                    return self.reply(201, s.create_event(user, self.data()))
                if method == 'POST' and path == '/api/model/draft':
                    from .services import organizer
                    organizer(user)
                    app.throttle('model:' + user['id'], 6)
                    return self.reply(200, draft(user, self.data().get('description'), app.model_client))
                match = re.fullmatch('/api/events/([\\w-]+)(/register|/attendees)?', path)
                if match:
                    eid, action = match.groups()
                    if method == 'POST' and action == '/register':
                        return self.reply(201, s.register(user, eid))
                    if method == 'GET' and action == '/attendees':
                        return self.reply(200, s.attendees(user, eid))
                    if method == 'PATCH' and (not action):
                        return self.reply(200, s.update_event(user, eid, self.data()))
                    if method == 'DELETE' and (not action):
                        s.delete_event(user, eid)
                        return self.reply(204)
                match = re.fullmatch('/api/registrations/([\\w-]+)', path)
                if method == 'DELETE' and match:
                    s.cancel(user, match[1])
                    return self.reply(204)
                raise Problem(404, 'Страницата не е намерена.')
        return ThreadingHTTPServer((host, port), Handler)

def main():
    logging.basicConfig(level=logging.INFO)
    settings = config()
    app = Application(settings)
    server = app.server('0.0.0.0', settings['port'])
    print(f"ClubEvents: {settings['base']}", flush=True)
    server.serve_forever()
if __name__ == '__main__':
    main()
