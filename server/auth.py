"""Password hashing, signed session cookies and a login rate limit."""
import base64
import hashlib
import hmac
import json
import secrets
import threading
import time

ITERATIONS = 600000


def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode('ascii')


def unb64(text):
    return base64.urlsafe_b64decode(text + '=' * (-len(text) % 4))


def hash_password(password, iterations=ITERATIONS):
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)
    return 'pbkdf2_sha256$%d$%s$%s' % (iterations, b64(salt), b64(dk))


def verify_password(password, stored):
    try:
        algo, iterations, salt, dk = stored.split('$')
        if algo != 'pbkdf2_sha256':
            return False
        calc = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), unb64(salt), int(iterations))
        return hmac.compare_digest(calc, unb64(dk))
    except Exception:
        return False


def password_tag(stored):
    """Short tag of the stored hash. Sessions carry it, so a new password signs every browser out."""
    return hashlib.sha256(stored.encode('utf-8')).hexdigest()[:16]


def make_session(key, tag, days):
    body = b64(json.dumps({'exp': int(time.time()) + days * 86400, 'pw': tag}, separators=(',', ':')).encode())
    return body + '.' + b64(hmac.new(key, body.encode(), hashlib.sha256).digest())


def check_session(key, tag, token):
    if not token or token.count('.') != 1:
        return False
    body, sig = token.split('.')
    want = b64(hmac.new(key, body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig.encode(), want.encode()):
        return False
    try:
        d = json.loads(unb64(body))
    except Exception:
        return False
    return isinstance(d, dict) and d.get('pw') == tag and isinstance(d.get('exp'), int) and d['exp'] > time.time()


class LoginLimiter:
    """At most `limit` wrong passwords per address in `window` seconds."""

    def __init__(self, limit=5, window=900):
        self.limit, self.window = limit, window
        self.fails = {}
        self.lock = threading.Lock()

    def _recent(self, ip, now):
        ts = [t for t in self.fails.get(ip, ()) if now - t < self.window]
        if ts:
            self.fails[ip] = ts
        else:
            self.fails.pop(ip, None)
        return ts

    def blocked(self, ip):
        with self.lock:
            return len(self._recent(ip, time.time())) >= self.limit

    def fail(self, ip):
        with self.lock:
            now = time.time()
            if len(self.fails) > 10000:
                for k in list(self.fails):
                    self._recent(k, now)
            self.fails.setdefault(ip, []).append(now)

    def reset(self, ip):
        with self.lock:
            self.fails.pop(ip, None)
