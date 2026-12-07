"""Interview Laps web server: the page, a password sign-in, and the JSON API the page uses.

Runs on 127.0.0.1 behind Caddy, which adds HTTPS. Python standard library only.

  GET  /healthz                 "ok", no sign-in needed
  GET  /login, POST /login      the sign-in form; POST /logout signs out
  GET  /, /app.js, /bank/...    the page (files in app/)
  GET  /api/config              {"grading": true|false}
  GET  /api/doc?path=P          one document: {"doc": {...}, "seq": N}
  GET  /api/list?coll=C         a collection: {"docs": [...], "seq": N}
  POST /api/write               {"ops": [...]}: set, update, delete, all or nothing
  GET  /api/events              server-sent events, one per changed document
  POST /api/grade               {"prompt": "..."}: Claude Code grades a typed answer
"""
import html
import json
import os
import secrets
import signal
import socket
import sys
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, unquote, urlsplit

import auth
import lapsdb
from grader import GradeError, Grader

COOKIE = 'laps_session'
TRUSTED = {'127.0.0.1', '::1', '::ffff:127.0.0.1'}
TYPES = {
    '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
    '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8',
    '.svg': 'image/svg+xml', '.png': 'image/png', '.ico': 'image/x-icon',
    '.txt': 'text/plain; charset=utf-8', '.webmanifest': 'application/manifest+json',
}
CSP = ("default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; media-src 'self'; "
       "object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
HEADERS = [
    ('Content-Security-Policy', CSP), ('X-Content-Type-Options', 'nosniff'), ('X-Frame-Options', 'DENY'),
    ('Referrer-Policy', 'same-origin'),
    ('Permissions-Policy', 'camera=(), geolocation=(), microphone=(self)'), ('X-Robots-Tag', 'noindex, nofollow'),
]
LOGIN = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex"><title>Sign in · Interview Laps</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f6f5f1;color:#1d1d1b;font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{width:min(22rem,calc(100% - 2rem))}
h1{font-size:1.5rem;margin:0 0 1.25rem}
label{display:block;font-weight:600;margin-bottom:.35rem}
input{box-sizing:border-box;width:100%;font:inherit;padding:.6rem .7rem;border:1px solid #b9b6ad;border-radius:8px;background:#fff;color:inherit}
button{margin-top:1rem;width:100%;font:inherit;font-weight:600;padding:.65rem;border:0;border-radius:8px;background:#1d1d1b;color:#fff;cursor:pointer}
.msg{margin:1rem 0 0;color:#a3261b}
@media (prefers-color-scheme:dark){body{background:#151513;color:#ecebe6}input{background:#22221f;border-color:#4a4943}button{background:#ecebe6;color:#151513}.msg{color:#ff8a7a}}
</style></head><body><main><h1>Interview Laps</h1>
<form method="post" action="/login"><input type="hidden" name="next" value="{next}">
<label for="pw">Password</label><input id="pw" name="password" type="password" autocomplete="current-password" required autofocus>
<button type="submit">Sign in</button>{msg}</form></main></body></html>
"""


def safe_next(v):
    """A same-site path to go back to after signing in."""
    if (isinstance(v, str) and v.startswith('/') and not v.startswith(('//', '/\\', '/login')) and len(v) < 500
            and all(32 < ord(ch) < 127 for ch in v)):
        return v
    return '/'


class App:
    """What every request shares."""

    def __init__(self, cfg, store, grader):
        self.cfg, self.store, self.grader = cfg, store, grader
        self.app_dir = os.path.realpath(cfg.app_dir)
        self.limiter = auth.LoginLimiter()
        self.stopping = threading.Event()
        self.cond = threading.Condition()
        store.on_write(self.wake)
        key = store.setting('secret')
        if not key:
            key = secrets.token_hex(32)
            store.set_setting('secret', key)
        self.key = bytes.fromhex(key)

    def wake(self):
        with self.cond:
            self.cond.notify_all()


class Handler(BaseHTTPRequestHandler):
    server_version = 'InterviewLaps/1'
    sys_version = ''

    def version_string(self):
        return self.server_version
    timeout = 75
    app = None

    def do_GET(self):
        self.dispatch('GET')

    def do_HEAD(self):
        self.dispatch('HEAD')

    def do_POST(self):
        self.dispatch('POST')

    def dispatch(self, method):
        self.sent = False
        try:
            self.route(method)
        except (BrokenPipeError, ConnectionResetError, socket.timeout):
            self.close_connection = True
        except Exception:
            traceback.print_exc()
            if not self.sent:
                try:
                    self.error(500, 'internal', 'Server error.')
                except Exception:
                    pass
            self.close_connection = True
        finally:
            self.app.store.close_thread()

    def route(self, method):
        url = urlsplit(self.path)
        path, self.query = url.path, parse_qs(url.query, max_num_fields=20)
        if path == '/healthz':
            return self.send_text(200, 'ok\n', head=method == 'HEAD')
        if path == '/login':
            return self.login() if method == 'POST' else self.login_page(nxt=safe_next(self.arg('next')))
        if path == '/logout' and method == 'POST':
            return self.logout()
        signed_in = self.signed_in()
        if path.startswith('/api/'):
            if not signed_in:
                return self.error(401, 'unauthenticated', 'Sign in again.')
            if method == 'POST' and self.headers.get('X-Laps') != '1':
                return self.error(403, 'forbidden', 'Missing the X-Laps header.')
            try:
                return self.api(method, path)
            except lapsdb.DbError as e:
                return self.error(e.status, e.code, e.message, index=e.index)
        if method not in ('GET', 'HEAD'):
            return self.error(405, 'method_not_allowed', 'Method not allowed.')
        if not signed_in:
            return self.redirect('/login' if path == '/' else '/login?next=' + quote(path, safe='/'))
        return self.static(path, head=method == 'HEAD')

    # API
    def api(self, method, path):
        app = self.app
        if method == 'GET' and path == '/api/config':
            return self.send_json(200, {'grading': app.grader.available()})
        if method == 'GET' and path == '/api/doc':
            doc, seq = app.store.get(self.arg('path'), with_seq=True)
            return self.send_json(200, {'doc': doc, 'seq': seq})
        if method == 'GET' and path == '/api/list':
            try:
                limit = int(self.arg('limit') or 1000)
            except ValueError:
                return self.error(400, 'invalid_argument', 'limit must be a number.')
            docs, seq = app.store.list(self.arg('coll'), limit=limit, with_seq=True)
            return self.send_json(200, {'docs': docs, 'seq': seq})
        if method == 'GET' and path == '/api/events':
            return self.events()
        if method == 'POST' and path == '/api/write':
            body = self.read_json(8 << 20)
            if body is not None:
                self.send_json(200, app.store.write(body.get('ops'), strict=body.get('strict') is True,
                                                    idempotency_key=body.get('idempotencyKey')))
            return
        if method == 'POST' and path == '/api/grade':
            return self.grade()
        return self.error(404, 'not_found', 'No such endpoint.')

    def events(self):
        app = self.app
        raw = self.headers.get('Last-Event-ID') or self.arg('since')
        try:
            since = int(raw) if raw not in (None, '') else None
        except ValueError:
            since = None
        start, resumed = app.store.stream_start(since)
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Accel-Buffering', 'no')
        self.common_headers()
        self.end_headers()
        self.sent = True
        self.close_connection = True
        hello = json.dumps({'from': start, 'resumed': resumed})
        self.wfile.write(('retry: 3000\nid: %d\nevent: hello\ndata: %s\n\n' % (start, hello)).encode())
        last = start
        quiet = time.monotonic()
        end = quiet + 3600
        while not app.stopping.is_set():
            rows = app.store.changes_since(last)
            if rows:
                chunk = []
                for seq, path, version in rows:
                    data = json.dumps({'seq': seq, 'path': path, 'version': version})
                    chunk.append('id: %d\nevent: change\ndata: %s\n\n' % (seq, data))
                    last = seq
                self.wfile.write(''.join(chunk).encode())
                quiet = time.monotonic()
                continue
            now = time.monotonic()
            if now >= end:
                break
            if now - quiet >= 20:
                self.wfile.write(b': ping\n\n')
                quiet = now
            with app.cond:
                app.cond.wait(0.5)

    def grade(self):
        body = self.read_json(256 << 10)
        if body is None:
            return
        prompt = body.get('prompt')
        if not isinstance(prompt, str) or not prompt.strip():
            return self.error(400, 'invalid_argument', 'prompt must be text.')
        try:
            result = self.app.grader.grade(prompt)
        except GradeError as e:
            return self.error(e.status, e.code, e.message, reason=e.reason)
        return self.send_json(200, {'result': result})

    # sign-in
    def signed_in(self):
        stored = self.app.store.setting('password')
        return bool(stored) and auth.check_session(self.app.key, auth.password_tag(stored), self.cookie(COOKIE))

    def login_page(self, status=200, msg='', nxt='/'):
        if status == 200 and self.signed_in():
            return self.redirect(nxt)
        page = LOGIN.replace('{next}', html.escape(nxt)).replace(
            '{msg}', '<p class="msg" role="alert">%s</p>' % html.escape(msg) if msg else '')
        self.send_bytes(status, page.encode('utf-8'), 'text/html; charset=utf-8', [('Cache-Control', 'no-store')])

    def login(self):
        if not self.same_origin():
            return self.send_text(403, 'Forbidden\n')
        raw = self.read_body(16 << 10)
        if raw is None:
            return
        form = parse_qs(raw.decode('utf-8', 'replace'), max_num_fields=10)
        nxt = safe_next((form.get('next') or ['/'])[0])
        ip = self.client_ip()
        if self.app.limiter.blocked(ip):
            return self.login_page(429, 'Too many wrong passwords. Wait 15 minutes, then try again.', nxt)
        stored = self.app.store.setting('password')
        if not stored:
            return self.login_page(503, 'No password is set yet. On the server, run ./laps password.', nxt)
        if not auth.verify_password((form.get('password') or [''])[0], stored):
            self.app.limiter.fail(ip)
            time.sleep(1)
            return self.login_page(403, 'That password is wrong.', nxt)
        self.app.limiter.reset(ip)
        days = self.app.cfg.session_days
        token = auth.make_session(self.app.key, auth.password_tag(stored), days)
        self.redirect(nxt, [self.session_cookie(token, days * 86400)])

    def logout(self):
        if not self.same_origin():
            return self.send_text(403, 'Forbidden\n')
        self.read_body(16 << 10)
        self.redirect('/login', [self.session_cookie('', 0)])

    def same_origin(self):
        origin = self.headers.get('Origin') or self.headers.get('Referer')
        if not origin:
            return True
        return origin != 'null' and urlsplit(origin).netloc == self.headers.get('Host', '')

    def session_cookie(self, value, max_age):
        mode = str(self.app.cfg.cookie_secure).lower()
        if mode in ('1', 'true', 'yes'):
            secure = True
        elif mode in ('0', 'false', 'no'):
            secure = False
        else:
            secure = (self.client_address[0] in TRUSTED
                      and self.headers.get('X-Forwarded-Proto', '').lower() == 'https')
        return '%s=%s; Path=/; Max-Age=%d; HttpOnly; SameSite=Lax%s' % (
            COOKIE, value, max_age, '; Secure' if secure else '')

    # files
    def static(self, path, head=False):
        rel = 'index.html' if path == '/' else unquote(path[1:])
        parts = rel.split('/')
        ctype = TYPES.get(os.path.splitext(rel)[1].lower())
        if not ctype or any(not p or p.startswith('.') for p in parts) or '\\' in rel or '\0' in rel:
            return self.send_text(404, 'Not found\n')
        full = os.path.realpath(os.path.join(self.app.app_dir, *parts))
        if not full.startswith(self.app.app_dir + os.sep) or not os.path.isfile(full):
            return self.send_text(404, 'Not found\n')
        st = os.stat(full)
        etag = '"%x-%x"' % (st.st_mtime_ns, st.st_size)
        cache = [('ETag', etag), ('Cache-Control', 'no-cache')]
        if etag in [t.strip() for t in self.headers.get('If-None-Match', '').split(',')]:
            self.send_response(304)
            for k, v in cache:
                self.send_header(k, v)
            self.common_headers()
            self.end_headers()
            self.sent = True
            return
        with open(full, 'rb') as f:
            data = f.read()
        self.send_bytes(200, data, ctype, cache, head=head)

    # plumbing
    def arg(self, name):
        v = self.query.get(name)
        return v[0] if v else None

    def cookie(self, name):
        for part in (self.headers.get('Cookie') or '').split(';'):
            k, _, v = part.strip().partition('=')
            if k == name:
                return v
        return None

    def client_ip(self):
        peer = self.client_address[0]
        headers = getattr(self, 'headers', None)
        fwd = headers.get('X-Forwarded-For') if headers else None
        if peer in TRUSTED and fwd:
            return fwd.split(',')[-1].strip() or peer
        return peer

    def read_body(self, limit):
        try:
            n = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            n = -1
        if n < 0:
            self.error(400, 'invalid_argument', 'Bad Content-Length.')
            return None
        if n > limit:
            self.close_connection = True
            self.error(413, 'too_large', 'The request is too large.')
            return None
        return self.rfile.read(n) if n else b''

    def read_json(self, limit):
        raw = self.read_body(limit)
        if raw is None:
            return None
        try:
            body = json.loads(raw.decode('utf-8'))
        except (UnicodeDecodeError, ValueError):
            body = None
        if not isinstance(body, dict):
            self.error(400, 'invalid_argument', 'The body must be a JSON object.')
            return None
        return body

    def common_headers(self):
        for k, v in HEADERS:
            self.send_header(k, v)
        if self.trustworthy():
            # Browsers honour this only on secure origins, and log an error for it on plain HTTP.
            self.send_header('Cross-Origin-Opener-Policy', 'same-origin')

    def trustworthy(self):
        """Whether the browser sees a secure origin: HTTPS through the proxy, or a direct local visit."""
        if self.client_address[0] not in TRUSTED:
            return False
        proto = self.headers.get('X-Forwarded-Proto', '').strip().lower()
        return proto == 'https' if proto else True

    def send_bytes(self, status, data, ctype, extra=(), head=False):
        self.send_response(status)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        for k, v in extra:
            self.send_header(k, v)
        self.common_headers()
        self.end_headers()
        self.sent = True
        if not head:
            self.wfile.write(data)

    def send_json(self, status, obj):
        data = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        self.send_bytes(status, data, 'application/json; charset=utf-8', [('Cache-Control', 'no-store')])

    def send_text(self, status, text, head=False):
        self.send_bytes(status, text.encode('utf-8'), 'text/plain; charset=utf-8', [('Cache-Control', 'no-store')], head)

    def error(self, status, code, message, **more):
        err = {'code': code, 'message': message}
        err.update((k, v) for k, v in more.items() if v is not None)
        self.send_json(status, {'error': err})

    def redirect(self, location, cookies=()):
        self.send_response(303)
        self.send_header('Location', location)
        for c in cookies:
            self.send_header('Set-Cookie', c)
        self.send_header('Content-Length', '0')
        self.send_header('Cache-Control', 'no-store')
        self.common_headers()
        self.end_headers()
        self.sent = True

    def log_request(self, code='-', size='-'):
        path = (getattr(self, 'path', '') or '').split('?', 1)[0]
        sys.stderr.write('%s %s %s %s\n' % (self.client_ip(), self.command or '-', path, code))

    def log_message(self, fmt, *args):
        sys.stderr.write('%s %s\n' % (self.client_ip(), fmt % args))


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 64


def make_server(cfg, store=None, grader=None):
    store = store or lapsdb.Store(cfg.db)
    app = App(cfg, store, grader or Grader.from_config(cfg))
    handler = type('LapsHandler', (Handler,), {'app': app})
    family = socket.AF_INET6 if ':' in cfg.host else socket.AF_INET
    httpd = type('LapsServer', (Server,), {'address_family': family})((cfg.host, cfg.port), handler)
    httpd.app = app
    return httpd


def serve(cfg):
    if not os.path.isfile(os.path.join(cfg.app_dir, 'index.html')):
        sys.exit('No page in %s' % cfg.app_dir)
    httpd = make_server(cfg)
    app = httpd.app
    app.store.prune()

    def stop(signum, frame):
        app.stopping.set()
        app.wake()
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print('Interview Laps on http://%s:%d (database %s; grading: %s)'
          % (cfg.host, httpd.server_address[1], cfg.db, app.grader.describe()), flush=True)
    if not app.store.setting('password'):
        print('No password is set yet: run ./laps password', flush=True)
    httpd.serve_forever(poll_interval=0.5)
    httpd.server_close()
