import http.client
import json
import os
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import auth  # noqa: E402
import config  # noqa: E402
import lapsdb  # noqa: E402
import web  # noqa: E402
from grader import GradeError, Grader  # noqa: E402

PASSWORD = 'correct horse battery'
APP_DIR = os.path.join(config.ROOT, 'app')


class FakeGrader:
    def __init__(self):
        self.reply = {'score': 7, 'verdict': 'ok', 'wrong': [], 'missing': [], 'better': 'b'}

    def available(self):
        return True

    def describe(self):
        return 'fake'

    def grade(self, prompt):
        if isinstance(self.reply, Exception):
            raise self.reply
        return self.reply


class WebTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cfg = config.Config({'LAPS_DATA': cls.dir.name, 'LAPS_PORT': '0', 'LAPS_APP': APP_DIR})
        cls.store = lapsdb.Store(cfg.db)
        cls.store.set_setting('password', auth.hash_password(PASSWORD, iterations=1000))
        cls.grader = FakeGrader()
        cls.httpd = web.make_server(cfg, cls.store, cls.grader)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, kwargs={'poll_interval': 0.1}, daemon=True)
        cls.thread.start()
        cls.cookie = cls.login(PASSWORD)[2]

    @classmethod
    def tearDownClass(cls):
        cls.httpd.app.stopping.set()
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.dir.cleanup()

    @classmethod
    def request(cls, method, path, body=None, headers=None, cookie=None):
        conn = http.client.HTTPConnection('127.0.0.1', cls.port, timeout=10)
        h = dict(headers or {})
        if cookie:
            h['Cookie'] = 'laps_session=' + cookie
        if isinstance(body, dict):
            body = json.dumps(body)
            h.setdefault('Content-Type', 'application/json')
        conn.request(method, path, body=body, headers=h)
        r = conn.getresponse()
        data = r.read()
        conn.close()
        return r, data

    @classmethod
    def login(cls, password, headers=None):
        r, data = cls.request('POST', '/login', body='password=' + password.replace(' ', '+') + '&next=/%23review',
                              headers=dict({'Content-Type': 'application/x-www-form-urlencoded'}, **(headers or {})))
        set_cookie = r.getheader('Set-Cookie') or ''
        token = set_cookie.split(';', 1)[0].split('=', 1)[1] if set_cookie else None
        return r, set_cookie, token

    def api(self, method, path, body=None, cookie=None, xlaps=True):
        r, data = self.request(method, path, body, {'X-Laps': '1'} if xlaps else {}, cookie or self.cookie)
        return r.status, json.loads(data)

    def test_health_and_sign_in_required(self):
        r, data = self.request('GET', '/healthz')
        self.assertEqual((r.status, data), (200, b'ok\n'))
        r, _ = self.request('GET', '/')
        self.assertEqual((r.status, r.getheader('Location')), (303, '/login'))
        r, _ = self.request('GET', '/app.js')
        self.assertEqual(r.getheader('Location'), '/login?next=/app.js')
        r, data = self.request('GET', '/api/config')
        self.assertEqual((r.status, json.loads(data)['error']['code']), (401, 'unauthenticated'))
        r, data = self.request('GET', '/login')
        self.assertEqual(r.status, 200)
        self.assertIn(b'type="password"', data)
        self.assertIn("frame-ancestors 'none'", r.getheader('Content-Security-Policy'))

    def test_login_cookie_flags(self):
        r, set_cookie, token = self.login(PASSWORD)
        self.assertEqual((r.status, r.getheader('Location')), (303, '/#review'))
        self.assertIn('HttpOnly', set_cookie)
        self.assertIn('SameSite=Lax', set_cookie)
        self.assertNotIn('Secure', set_cookie)
        r, set_cookie, _ = self.login(PASSWORD, {'X-Forwarded-Proto': 'https'})
        self.assertIn('Secure', set_cookie)
        r, _ = self.request('POST', '/login', body='password=x', headers={
            'Content-Type': 'application/x-www-form-urlencoded', 'Origin': 'https://evil.example', 'Host': 'laps.example'})
        self.assertEqual(r.status, 403)

    def test_opener_policy_only_on_secure_origins(self):
        # Plain HTTP through the proxy (a bare IP with no certificate) gets no Cross-Origin-Opener-Policy.
        for proto, expected in ((None, 'same-origin'), ('https', 'same-origin'), ('http', None)):
            r, _ = self.request('GET', '/login', headers={'X-Forwarded-Proto': proto} if proto else None)
            self.assertEqual(r.getheader('Cross-Origin-Opener-Policy'), expected, proto)
            self.assertIn("frame-ancestors 'none'", r.getheader('Content-Security-Policy'))

    def test_wrong_password_and_rate_limit(self):
        headers = {'X-Forwarded-For': '203.0.113.9'}
        for _ in range(5):
            r, set_cookie, _ = self.login('wrong password', headers)
            self.assertEqual(r.status, 403)
            self.assertEqual(set_cookie, '')
        r, _, _ = self.login(PASSWORD, headers)
        self.assertEqual(r.status, 429)
        r, _, token = self.login(PASSWORD, {'X-Forwarded-For': '203.0.113.10'})
        self.assertEqual(r.status, 303)

    def test_bad_cookies(self):
        for bad in ('', 'x', 'a.b', self.cookie + 'x', self.cookie.split('.')[0] + '.' + 'A' * 43):
            r, _ = self.request('GET', '/api/config', cookie=bad)
            self.assertEqual(r.status, 401, bad)

    def test_page_files(self):
        r, data = self.request('GET', '/', cookie=self.cookie)
        self.assertEqual(r.status, 200)
        self.assertIn(b'runtime.js', data)
        etag = r.getheader('ETag')
        r, _ = self.request('GET', '/', headers={'If-None-Match': etag}, cookie=self.cookie)
        self.assertEqual(r.status, 304)
        r, data = self.request('GET', '/bank/index.json', cookie=self.cookie)
        self.assertEqual((r.status, r.getheader('Content-Type')), (200, 'application/json; charset=utf-8'))
        for path in ('/../server/web.py', '/%2e%2e/server/web.py', '/bank/../../laps', '/.git/config',
                     '/bank/%2e%2e/%2e%2e/server/auth.py', '/app.js%00.json', '/bank//index.json', '/nope.json',
                     '/bank/index.json/x', '/README.md'):
            r, _ = self.request('GET', path, cookie=self.cookie)
            self.assertEqual(r.status, 404, path)

    def test_api_documents(self):
        status, body = self.api('POST', '/api/write', {'ops': [{'op': 'set', 'path': 'srs/1.2', 'data': {'due': '2026-12-08'}}]}, xlaps=False)
        self.assertEqual((status, body['error']['code']), (403, 'forbidden'))
        status, body = self.api('POST', '/api/write', {'ops': [{'op': 'set', 'path': 'srs/1.2', 'data': {'due': '2026-12-08'}}]})
        self.assertEqual(status, 200)
        self.assertEqual(body['docs'][0]['data'], {'due': '2026-12-08'})
        status, body = self.api('GET', '/api/doc?path=srs/1.2')
        self.assertEqual((status, body['doc']['exists'], body['doc']['version']), (200, True, 1))
        self.assertGreaterEqual(body['seq'], 1)
        status, body = self.api('GET', '/api/list?coll=srs&limit=10')
        self.assertEqual([d['id'] for d in body['docs']], ['1.2'])
        status, body = self.api('POST', '/api/write', {'ops': [{'op': 'update', 'path': 'srs/9.9', 'data': {}}]})
        self.assertEqual((status, body['error']['code'], body['error']['index']), (404, 'not_found', 0))
        status, body = self.api('GET', '/api/doc?path=../x')
        self.assertEqual((status, body['error']['code']), (400, 'invalid_argument'))
        r, data = self.request('POST', '/api/write', body='not json', headers={'X-Laps': '1'}, cookie=self.cookie)
        self.assertEqual(r.status, 400)
        status, body = self.api('GET', '/api/config')
        self.assertEqual(body, {'grading': True})

    def test_events_stream(self):
        sock = socket.create_connection(('127.0.0.1', self.port), timeout=5)
        sock.sendall(('GET /api/events HTTP/1.1\r\nHost: x\r\nCookie: laps_session=%s\r\n\r\n' % self.cookie).encode())
        f = sock.makefile('rb')
        self.assertIn(b'200', f.readline())
        while f.readline().strip():
            pass
        events = []

        def read_event():
            ev = {}
            while True:
                line = f.readline().decode().rstrip('\n')
                if not line:
                    if ev:
                        return ev
                    continue
                if line.startswith(':'):
                    continue
                k, _, v = line.partition(': ')
                ev[k] = v
        hello = read_event()
        self.assertEqual(hello['event'], 'hello')
        start = json.loads(hello['data'])['from']
        self.api('POST', '/api/write', {'ops': [{'op': 'set', 'path': 'srs/3.1', 'data': {'x': 1}}]})
        ev = read_event()
        self.assertEqual(ev['event'], 'change')
        change = json.loads(ev['data'])
        self.assertEqual((change['path'], change['version']), ('srs/3.1', 1))
        self.assertGreater(change['seq'], start)
        self.assertEqual(int(ev['id']), change['seq'])
        # a write from another process (the CLI) shows up too
        other = lapsdb.Store(self.store.path)
        other.write([{'op': 'update', 'path': 'srs/3.1', 'data': {'x': 2}}])
        other.close_thread()
        ev = read_event()
        self.assertEqual(json.loads(ev['data'])['version'], 2)
        sock.close()

    def test_grade(self):
        status, body = self.api('POST', '/api/grade', {'prompt': 'grade this'})
        self.assertEqual((status, body['result']['score']), (200, 7))
        self.grader.reply = GradeError('rate_limited', 'limit', 'usage_limit')
        status, body = self.api('POST', '/api/grade', {'prompt': 'grade this'})
        self.assertEqual((status, body['error']['code'], body['error']['reason']), (429, 'rate_limited', 'usage_limit'))
        self.grader.reply = {'score': 7, 'verdict': 'ok', 'wrong': [], 'missing': [], 'better': 'b'}
        status, body = self.api('POST', '/api/grade', {'prompt': ''})
        self.assertEqual(status, 400)

    def test_new_password_signs_out(self):
        _, _, token = self.login(PASSWORD)
        self.store.set_setting('password', auth.hash_password('another password!', iterations=1000))
        try:
            r, _ = self.request('GET', '/api/config', cookie=token)
            self.assertEqual(r.status, 401)
        finally:
            self.store.set_setting('password', auth.hash_password(PASSWORD, iterations=1000))
        type(self).cookie = self.login(PASSWORD)[2]

    def test_logout(self):
        r, _ = self.request('POST', '/logout', cookie=self.cookie)
        self.assertEqual(r.status, 303)
        self.assertIn('Max-Age=0', r.getheader('Set-Cookie'))


class GraderTest(unittest.TestCase):
    def fake_claude(self, script):
        d = tempfile.mkdtemp()
        path = os.path.join(d, 'claude')
        with open(path, 'w') as f:
            f.write('#!%s\n%s' % (sys.executable, script))
        os.chmod(path, stat.S_IRWXU)
        return path

    def test_structured_output(self):
        path = self.fake_claude('import json, sys\nassert "--safe-mode" in sys.argv\nsys.stdin.read()\n'
                                'print(json.dumps({"subtype": "success", "is_error": False, "result": "",'
                                ' "structured_output": {"score": 8, "verdict": "v", "wrong": [], "missing": [], "better": "b"}}))\n')
        g = Grader('claude', path, workdir=tempfile.mkdtemp())
        self.assertEqual(g.grade('p')['score'], 8)

    def test_old_cli_falls_back(self):
        path = self.fake_claude('import json, sys\nif "--safe-mode" in sys.argv:\n'
                                '    sys.stderr.write("error: unknown option \'--safe-mode\'\\n"); sys.exit(1)\n'
                                'sys.stdin.read()\nprint(json.dumps({"subtype": "success", "is_error": False,'
                                ' "result": "```json\\n{\\"score\\": 6, \\"verdict\\": \\"v\\"}\\n```"}))\n')
        g = Grader('claude', path, workdir=tempfile.mkdtemp())
        self.assertEqual(g.grade('p')['score'], 6)
        self.assertFalse(g.modern)

    def test_errors(self):
        cases = [
            ({'is_error': True, 'result': 'Claude AI usage limit reached|1765000000'}, 'rate_limited'),
            ({'is_error': True, 'result': 'Invalid API key · Please run /login'}, 'session_expired'),
            ({'is_error': False, 'subtype': 'success', 'result': 'no json here'}, 'invalid_json'),
            ({'is_error': True, 'result': 'Something else broke'}, 'unavailable'),
        ]
        for envelope, code in cases:
            proc = subprocess.CompletedProcess([], 1, json.dumps(envelope), '')
            with self.assertRaises(GradeError) as cm:
                Grader.parse(proc)
            self.assertEqual(cm.exception.code, code, envelope)
        self.assertFalse(Grader('off').available())
        self.assertFalse(Grader('claude', '/nonexistent/claude').available())


if __name__ == '__main__':
    unittest.main()
