"""Settings for Interview Laps.

Read from data/laps.env (KEY=VALUE lines, the same file the systemd unit loads), and
overridden by LAPS_* environment variables.
"""
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read_env_file(path):
    out = {}
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                k, v = line.split('=', 1)
                k, v = k.strip(), v.strip()
                if k.startswith('export '):
                    k = k[7:].strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in '"\'':
                    v = v[1:-1]
                out[k] = v
    except FileNotFoundError:
        pass
    return out


class Config:
    def __init__(self, environ=None):
        env = os.environ if environ is None else environ
        self.root = ROOT
        self.data_dir = env.get('LAPS_DATA') or os.path.join(ROOT, 'data')
        self.env_file = env.get('LAPS_ENV_FILE') or os.path.join(self.data_dir, 'laps.env')
        vals = read_env_file(self.env_file)
        vals.update({k: v for k, v in env.items() if k.startswith('LAPS_')})
        get = lambda k, d=None: vals.get(k) or d
        self.db = get('LAPS_DB', os.path.join(self.data_dir, 'laps.db'))
        self.app_dir = get('LAPS_APP', os.path.join(ROOT, 'app'))
        self.host = get('LAPS_HOST', '127.0.0.1')
        self.port = int(get('LAPS_PORT', '8787'))
        self.url = get('LAPS_URL', '').rstrip('/')
        self.tz = get('LAPS_TZ')
        self.grader = get('LAPS_GRADER', 'auto')
        self.claude_bin = get('LAPS_CLAUDE_BIN')
        self.grader_model = get('LAPS_GRADER_MODEL')
        self.grader_effort = get('LAPS_GRADER_EFFORT')
        self.cookie_secure = get('LAPS_COOKIE_SECURE', 'auto')
        self.session_days = int(get('LAPS_SESSION_DAYS', '30'))


def zone(name):
    """The tzinfo for an IANA name, or None when unset or unknown."""
    if not name:
        return None
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo(name)
    except Exception:
        return None


def today(tz_name=None):
    """The user's date, YYYY-MM-DD, in LAPS_TZ (the server's own zone when unset)."""
    tz = zone(tz_name)
    return (datetime.now(tz) if tz else datetime.now()).strftime('%Y-%m-%d')


def now_utc():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
