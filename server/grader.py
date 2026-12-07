"""Grades a typed answer with the Claude Code CLI installed and signed in on this server.

`claude -p` answers one prompt headless and prints a JSON result; with --json-schema the grade
comes back as structured output. It uses the server's own Claude Code sign-in, so grades count
toward that account's usage, and no API key is needed.
"""
import json
import os
import re
import shutil
import subprocess
import threading

SCHEMA = {
    'type': 'object',
    'properties': {
        'score': {'type': 'integer', 'minimum': 0, 'maximum': 10},
        'verdict': {'type': 'string'},
        'wrong': {'type': 'array', 'items': {'type': 'string'}},
        'missing': {'type': 'array', 'items': {'type': 'string'}},
        'better': {'type': 'string'},
    },
    'required': ['score', 'verdict', 'wrong', 'missing', 'better'],
    'additionalProperties': False,
}
SYSTEM = ('You grade answers given in Java interview practice. Follow the grading instructions in the message '
          'and reply with only the JSON object it asks for, in English.')
CANDIDATES = ['~/.local/bin/claude', '~/.claude/local/claude', '/usr/local/bin/claude', '/usr/bin/claude',
              '~/.npm-global/bin/claude', '~/.bun/bin/claude', '/opt/homebrew/bin/claude']
MAX_PROMPT = 60000


class GradeError(Exception):
    STATUS = {'rate_limited': 429, 'prompt_too_large': 413, 'invalid_json': 502}

    def __init__(self, code, message, reason=None):
        Exception.__init__(self, message)
        self.code, self.message, self.reason = code, message, reason

    @property
    def status(self):
        return self.STATUS.get(self.code, 503)


def find_claude(configured=None):
    if configured:
        p = os.path.expanduser(configured)
        return p if os.path.isfile(p) and os.access(p, os.X_OK) else None
    found = shutil.which('claude')
    if found:
        return found
    for c in CANDIDATES:
        p = os.path.expanduser(c)
        if os.path.isfile(p) and os.access(p, os.X_OK):
            return p
    return None


def extract_json(text):
    text = re.sub(r'^```(?:json)?\s*|\s*```$', '', (text or '').strip())
    start, end = text.find('{'), text.rfind('}')
    if start < 0 or end <= start:
        return None
    try:
        return json.loads(text[start:end + 1])
    except ValueError:
        return None


class Grader:
    def __init__(self, mode='auto', bin_path=None, model=None, effort=None, workdir='.', timeout=180):
        self.mode = mode if mode in ('auto', 'claude', 'off') else 'auto'
        self.bin = None if self.mode == 'off' else find_claude(bin_path)
        self.model, self.effort, self.workdir, self.timeout = model, effort, workdir, timeout
        self.modern = True  # flips off if the installed CLI is too old for the newer flags
        self.slots = threading.BoundedSemaphore(2)

    @classmethod
    def from_config(cls, cfg):
        return cls(cfg.grader, cfg.claude_bin, cfg.grader_model, cfg.grader_effort, os.path.join(cfg.data_dir, 'grader'))

    def available(self):
        return bool(self.bin)

    def describe(self):
        if self.mode == 'off':
            return 'off (LAPS_GRADER=off)'
        return 'Claude Code at %s' % self.bin if self.bin else 'off (claude not found; set LAPS_CLAUDE_BIN)'

    def args(self, modern):
        a = [self.bin, '-p', '--output-format', 'json']
        if modern:
            a += ['--tools', '', '--strict-mcp-config', '--safe-mode', '--no-session-persistence',
                  '--system-prompt', SYSTEM, '--json-schema', json.dumps(SCHEMA, separators=(',', ':'))]
            if self.effort:
                a += ['--effort', self.effort]
        else:
            a += ['--max-turns', '3']
        if self.model:
            a += ['--model', self.model]
        return a

    def grade(self, prompt):
        if not self.bin:
            raise GradeError('sampling_disabled', 'Grading is off on this server.')
        if len(prompt) > MAX_PROMPT:
            raise GradeError('prompt_too_large', 'The answer is too long to grade.')
        if not self.slots.acquire(blocking=False):
            raise GradeError('rate_limited', 'Another grade is still running.')
        try:
            return self._grade(prompt)
        finally:
            self.slots.release()

    def _grade(self, prompt):
        os.makedirs(self.workdir, exist_ok=True)
        env = dict(os.environ)
        # An npm or nvm install needs `node` from the same folder as `claude`.
        dirs = [os.path.dirname(self.bin), os.path.dirname(os.path.realpath(self.bin))]
        env['PATH'] = os.pathsep.join(dirs + [env.get('PATH') or '/usr/local/bin:/usr/bin:/bin'])
        for modern in ([True, False] if self.modern else [False]):
            try:
                proc = subprocess.run(self.args(modern), input=prompt, capture_output=True, text=True,
                                      encoding='utf-8', errors='replace', timeout=self.timeout,
                                      cwd=self.workdir, env=env)
            except subprocess.TimeoutExpired:
                raise GradeError('unavailable', 'Grading took longer than %d seconds.' % self.timeout)
            except OSError as e:
                raise GradeError('sampling_disabled', 'Claude Code could not start: %s' % e)
            if modern and proc.returncode != 0 and 'unknown option' in (proc.stderr + proc.stdout).lower():
                self.modern = False
                continue
            return self.parse(proc)
        raise GradeError('unavailable', 'Claude Code did not run.')

    @staticmethod
    def parse(proc):
        out = (proc.stdout or '').strip()
        try:
            env = json.loads(out) if out else None
        except ValueError:
            env = None
        text = ''
        if isinstance(env, dict):
            text = env.get('result') if isinstance(env.get('result'), str) else ''
            if not env.get('is_error') and env.get('subtype', 'success') == 'success':
                grade = env.get('structured_output')
                if not isinstance(grade, dict):
                    grade = extract_json(text)
                if isinstance(grade, dict):
                    return grade
                raise GradeError('invalid_json', 'The reply was not a grade.')
        blob = ' '.join([text, '' if isinstance(env, dict) else out, proc.stderr or '']).lower()
        if 'usage limit' in blob or 'limit reached' in blob:
            raise GradeError('rate_limited', 'The Claude usage limit is reached.', 'usage_limit')
        if 'rate limit' in blob or 'overloaded' in blob:
            raise GradeError('rate_limited', 'Claude is busy.')
        if any(s in blob for s in ('/login', 'not logged in', 'invalid api key', 'authentication', 'oauth token')):
            raise GradeError('session_expired', 'Claude Code on the server is not signed in.')
        if 'prompt is too long' in blob:
            raise GradeError('prompt_too_large', 'The answer is too long to grade.')
        if isinstance(env, dict) and 'structured_output' in str(env.get('subtype')):
            raise GradeError('invalid_json', 'The reply was not a grade.')
        detail = (text or proc.stderr or out or 'no output').strip()[-300:]
        raise GradeError('unavailable', 'Grading failed: %s' % detail)
