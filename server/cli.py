"""laps: the Interview Laps command line. Claude Code reads and writes the answers with it.

Reading:
  laps status                         lap, chapter, each chapter's status and next question
  laps chapter N [--lap L]            a chapter in file order: answered, score, mistakes, open follow-ups
  laps get PATH                       one document, with its version
  laps list COLLECTION [--where field=value ...] [--fields a,b,...]
  laps bank QID [--brief]             a question from the bank: titles, Russian reference answer, next/prev
  laps today | laps now               the user's date (LAPS_TZ) | an ISO timestamp for updatedAt
Writing:
  laps write [FILE]                   apply write ops (JSON) from FILE or stdin, all or nothing
Server:
  laps init | laps password | laps serve | laps doctor
  laps export [FILE] | laps import FILE [--overwrite] | laps backup
"""
import argparse
import getpass
import glob
import gzip
import json
import os
import re
import secrets
import subprocess
import sys
from collections import Counter
from datetime import datetime

import auth
import config
import lapsdb
from grader import GradeError, Grader

QID = re.compile(r'^\d{1,2}\.\d{1,3}$')
ENV_TEMPLATE = """# Interview Laps settings, read by ./laps and by the systemd service.
LAPS_HOST=127.0.0.1
LAPS_PORT=8787
# The address you open the page at, e.g. https://laps.example.com
LAPS_URL={url}
# Your time zone (answers are dated by your day, not the server's)
LAPS_TZ={tz}
# Grading typed answers on the page runs `claude -p` as the service's user.
# LAPS_GRADER=off
# LAPS_CLAUDE_BIN=/home/you/.local/bin/claude
# LAPS_GRADER_MODEL=sonnet
"""


class Fail(Exception):
    def __init__(self, code, message):
        Exception.__init__(self, message)
        self.code, self.message = code, message


def out(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False, indent=1) + '\n')


def open_store(cfg):
    if not os.path.isfile(cfg.db):
        raise Fail('not_found', 'No database at %s. Run ./laps init first.' % cfg.db)
    return lapsdb.Store(cfg.db)


def read_json_file(path):
    opener = gzip.open if path.endswith('.gz') else open
    with opener(path, 'rt', encoding='utf-8') as f:
        return json.load(f)


def load_index(cfg):
    with open(os.path.join(cfg.app_dir, 'bank', 'index.json'), encoding='utf-8') as f:
        return json.load(f)


def load_chapter(cfg, n):
    with open(os.path.join(cfg.app_dir, 'bank', 'ch%02d.json' % n), encoding='utf-8') as f:
        return json.load(f)


def pick(data, field):
    cur = data
    for part in field.split('.'):
        if not isinstance(cur, dict) or part not in cur:
            return None, False
        cur = cur[part]
    return cur, True


def local_zone_name():
    try:
        with open('/etc/timezone', encoding='utf-8') as f:
            name = f.read().strip()
            if name:
                return name
    except OSError:
        pass
    try:
        target = os.path.realpath('/etc/localtime')
        if '/zoneinfo/' in target:
            return target.split('/zoneinfo/', 1)[1]
    except OSError:
        pass
    return ''


# reading
def cmd_get(cfg, a):
    d = open_store(cfg).get(a.path)
    out({'path': d['path'], 'exists': d['exists'], 'version': d['version'], 'updatedAt': d['updatedAt'], 'data': d['data']})


def cmd_list(cfg, a):
    docs = open_store(cfg).list(a.collection, limit=a.limit)
    for cond in a.where:
        field, sep, raw = cond.partition('=')
        if not sep:
            raise Fail('invalid_argument', '--where takes field=value, not %r' % cond)
        try:
            want = json.loads(raw)
        except ValueError:
            want = raw
        keep = []
        for d in docs:
            got, has = pick(d['data'], field.strip())
            if has and (got == want or (isinstance(got, str) and got == raw)):
                keep.append(d)
        docs = keep
    fields = [f.strip() for f in a.fields.split(',') if f.strip()] if a.fields else None
    rows = []
    for d in docs:
        data = d['data']
        if fields:
            data = {f: v for f, (v, has) in ((f, pick(data, f)) for f in fields) if has}
        rows.append({'id': d['id'], 'version': d['version'], 'data': data})
    out(rows)


def cmd_bank(cfg, a):
    if not QID.match(a.qid):
        raise Fail('invalid_argument', 'A question id looks like 2.13')
    try:
        q = load_chapter(cfg, int(a.qid.split('.')[0]))['questions'].get(a.qid)
    except OSError:
        q = None
    if not q:
        raise Fail('not_found', 'No question %s in the bank' % a.qid)
    keys = ['id', 'chapter', 'titleEn', 'titleRu', 'section', 'prevId', 'nextId', 'source'] + ([] if a.brief else ['bodyRu'])
    out({k: q.get(k) for k in keys})


def chapter_info(state, lap, n):
    return (((state.get('laps') or {}).get(str(lap)) or {}).get('chapters') or {}).get(str(n)) or {}


def cmd_status(cfg, a):
    store = open_store(cfg)
    st = store.get('meta/state')
    if not st['exists']:
        print('No progress yet: meta/state is missing. Import the data (./laps import FILE) or start lap 1.')
        return
    s, ix = st['data'], load_index(cfg)
    lap, current = s.get('lap'), s.get('chapter')
    answered = Counter(d['data'].get('chapter') for d in store.list('laps/%s/attempts' % lap))
    rows = []
    for c in ix['chapters']:
        info = chapter_info(s, lap, c['n'])
        if info or answered.get(c['n']):
            rows.append({'chapter': c['n'], 'title': c['titleEn'], 'status': info.get('status'),
                         'next': info.get('next'), 'reviewStartedAt': info.get('reviewStartedAt'),
                         'answered': answered.get(c['n'], 0), 'questions': len(c['questions'])})
    if a.json:
        out({'lap': lap, 'chapter': current, 'version': st['version'], 'updatedAt': s.get('updatedAt'), 'chapters': rows})
        return
    print('Lap %s, chapter %s. meta/state is at version %d, updated %s.' % (lap, current, st['version'], s.get('updatedAt')))
    for r in rows:
        where = ('next %s' % r['next']) if r['next'] else ('review since %s' % r['reviewStartedAt']) if r['status'] == 'review' else ''
        print('  %s %2d  %-26s %-12s %-24s %d of %d answered' % (
            '>' if r['chapter'] == current else ' ', r['chapter'], r['title'][:26], r['status'] or '-', where,
            r['answered'], r['questions']))
    if cfg.url:
        print('Page: %s' % cfg.url)


def cmd_chapter(cfg, a):
    store = open_store(cfg)
    st = store.get('meta/state')['data'] or {}
    lap = a.lap or st.get('lap') or 1
    ix = load_index(cfg)
    c = next((x for x in ix['chapters'] if x['n'] == a.n), None)
    if not c:
        raise Fail('not_found', 'No chapter %d' % a.n)
    info = chapter_info(st, lap, a.n)
    atts = {d['id']: d for d in store.list('laps/%s/attempts' % lap)}
    since = info.get('reviewStartedAt')
    qs = []
    for q in c['questions']:
        row = {'id': q['id'], 'title': q['en']}
        d = atts.get(q['id'])
        if d:
            data = d['data']
            reviews = data.get('reviews') if isinstance(data.get('reviews'), dict) else {}
            dates = sorted(str(r.get('date')) for r in reviews.values() if isinstance(r, dict) and r.get('date'))
            fus = data.get('followUps') if isinstance(data.get('followUps'), dict) else {}
            row.update({'version': d['version'], 'score': data.get('score'), 'date': data.get('date'),
                        'wrong': len(data.get('wrong') or []),
                        'openFollowUps': sorted(k for k, f in fus.items() if isinstance(f, dict) and not f.get('done')),
                        'lastReview': dates[-1] if dates else None})
            if since:
                row['reviewedSinceStart'] = bool(dates and dates[-1] >= since)
        else:
            row['answered'] = False
        qs.append(row)
    out({'lap': lap, 'chapter': a.n, 'title': c['titleEn'], 'status': info.get('status'), 'next': info.get('next'),
         'reviewStartedAt': since, 'questions': qs})


def cmd_today(cfg, a):
    print(config.today(cfg.tz))


def cmd_now(cfg, a):
    print(config.now_utc())


# writing
def cmd_write(cfg, a):
    text = sys.stdin.read() if not a.file or a.file == '-' else open(a.file, encoding='utf-8').read()
    try:
        body = json.loads(text)
    except ValueError as e:
        raise Fail('invalid_argument', 'The ops are not valid JSON: %s' % e)
    key = None
    if isinstance(body, dict) and 'ops' in body:
        ops, key = body['ops'], body.get('idempotencyKey')
    elif isinstance(body, dict):
        ops = [body]
    else:
        ops = body
    res = open_store(cfg).write(ops, strict=not a.loose, idempotency_key=key)
    out({'ok': True, 'results': res['results']})


# data
def cmd_export(cfg, a):
    data = open_store(cfg).export()
    text = json.dumps(data, ensure_ascii=False, indent=1) + '\n'
    if not a.file or a.file == '-':
        sys.stdout.write(text)
        return
    with open(a.file, 'w', encoding='utf-8') as f:
        f.write(text)
    print('Wrote %d documents to %s' % (len(data['docs']), a.file))


def cmd_import(cfg, a):
    res = open_store(cfg).import_backup(read_json_file(a.file), overwrite=a.overwrite)
    print('Imported %d documents; kept %d that were already here.' % (res['written'], res['kept']))


def cmd_backup(cfg, a):
    folder = a.dir or os.path.join(cfg.data_dir, 'backups')
    os.makedirs(folder, mode=0o700, exist_ok=True)
    store = open_store(cfg)
    name = os.path.join(folder, 'laps-%s.json.gz' % datetime.now().strftime('%Y%m%d-%H%M%S'))
    with gzip.open(name, 'wt', encoding='utf-8') as f:
        json.dump(store.export(), f, ensure_ascii=False)
    for old in sorted(glob.glob(os.path.join(folder, 'laps-*.json.gz')))[:-max(1, a.keep)]:
        os.remove(old)
    store.prune()
    print(name)


# server
def cmd_init(cfg, a):
    os.makedirs(cfg.data_dir, mode=0o700, exist_ok=True)
    store = lapsdb.Store(cfg.db)
    if not store.setting('secret'):
        store.set_setting('secret', secrets.token_hex(32))
    if not os.path.exists(cfg.env_file):
        with open(cfg.env_file, 'w', encoding='utf-8') as f:
            f.write(ENV_TEMPLATE.format(tz=a.tz or local_zone_name(), url=a.url or ''))
        print('Wrote %s' % cfg.env_file)
    print('Database: %s' % cfg.db)
    if not store.setting('password'):
        print('Next: set the sign-in password with ./laps password')


def cmd_password(cfg, a):
    store = open_store(cfg)
    if a.generate:
        pw = secrets.token_urlsafe(15)
    elif a.stdin:
        pw = sys.stdin.readline().rstrip('\r\n')
    else:
        if not sys.stdin.isatty():
            raise Fail('invalid_argument', 'No terminal here: use --stdin, or --generate to make a password.')
        pw = getpass.getpass('New password: ')
        if pw != getpass.getpass('Again: '):
            raise Fail('invalid_argument', 'The two passwords differ. Nothing changed.')
    if len(pw) < 10:
        raise Fail('invalid_argument', 'Use at least 10 characters.')
    store.set_setting('password', auth.hash_password(pw))
    if a.generate:
        print('Password: %s' % pw)
    print('Password set. Browsers that were signed in have to sign in again.')


def cmd_serve(cfg, a):
    import web
    if a.host:
        cfg.host = a.host
    if a.port is not None:
        cfg.port = a.port
    open_store(cfg)
    web.serve(cfg)


def cmd_doctor(cfg, a):
    def line(ok, msg):
        print(('ok    ' if ok else 'WARN  ') + msg)
    line(sys.version_info >= (3, 8), 'Python %s' % sys.version.split()[0])
    line(all(os.path.isfile(os.path.join(cfg.app_dir, f)) for f in ('index.html', 'runtime.js', 'bank/index.json')),
         'page files in %s' % cfg.app_dir)
    if os.path.isfile(cfg.db):
        store = lapsdb.Store(cfg.db)
        mode = os.stat(cfg.db).st_mode & 0o777
        counts = store.counts()
        line(True, 'database %s: %d documents' % (cfg.db, sum(counts.values())))
        line(not mode & 0o077, 'database file mode %o' % mode)
        line(bool(store.setting('password')), 'sign-in password %s' % ('set' if store.setting('password') else 'not set: run ./laps password'))
        line(store.get('meta/state')['exists'], 'progress pointer meta/state %s' % (
            'present' if store.get('meta/state')['exists'] else 'missing: import the data'))
    else:
        line(False, 'no database at %s: run ./laps init' % cfg.db)
    line(bool(cfg.tz) and config.zone(cfg.tz) is not None,
         'time zone %s, today is %s' % (cfg.tz or '(LAPS_TZ not set: using the server zone)', config.today(cfg.tz)))
    line(bool(cfg.url), 'page address %s' % (cfg.url or '(LAPS_URL not set)'))
    g = Grader.from_config(cfg)
    line(g.available() or g.mode == 'off', 'grading: %s' % g.describe())
    if g.available():
        try:
            v = subprocess.run([g.bin, '--version'], capture_output=True, text=True, timeout=30).stdout.strip()
            line(bool(v), 'claude --version: %s' % (v or 'no output'))
        except (OSError, subprocess.TimeoutExpired) as e:
            line(False, 'claude --version failed: %s' % e)
        if a.grade:
            try:
                r = g.grade('Grade this answer 0-10. Question: What does the final keyword do on a variable? '
                            'Answer: It can be assigned only once. Reply with only this JSON object: '
                            '{"score": 0, "verdict": "", "wrong": [], "missing": [], "better": ""}')
                line(isinstance(r.get('score'), int), 'test grade: %s/10' % r.get('score'))
            except GradeError as e:
                line(False, 'test grade failed (%s): %s' % (e.code, e.message))


def build_parser():
    p = argparse.ArgumentParser(prog='laps', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(metavar='command')

    def cmd(name, fn, help_text):
        s = sub.add_parser(name, help=help_text, description=help_text)
        s.set_defaults(fn=fn)
        return s

    cmd('status', cmd_status, 'where you are: lap, chapter, and each chapter\'s next question').add_argument('--json', action='store_true')
    s = cmd('chapter', cmd_chapter, 'a chapter\'s questions in file order, with what each attempt still needs')
    s.add_argument('n', type=int)
    s.add_argument('--lap', type=int)
    cmd('get', cmd_get, 'print one document and its version').add_argument('path')
    s = cmd('list', cmd_list, 'print the documents of a collection, sorted by id')
    s.add_argument('collection')
    s.add_argument('--where', action='append', default=[], metavar='FIELD=VALUE', help='keep documents where FIELD equals VALUE (JSON or text)')
    s.add_argument('--fields', help='comma-separated fields to print (dots reach into maps)')
    s.add_argument('--limit', type=int, default=1000)
    s = cmd('bank', cmd_bank, 'print a question from the bank')
    s.add_argument('qid')
    s.add_argument('--brief', action='store_true', help='leave out the Russian reference answer')
    cmd('today', cmd_today, 'the user\'s date, YYYY-MM-DD')
    cmd('now', cmd_now, 'the time now, for updatedAt')
    s = cmd('write', cmd_write, 'apply write ops from FILE or stdin: a list of ops, one op, or {"ops": [...]}')
    s.add_argument('file', nargs='?')
    s.add_argument('--loose', action='store_true', help='allow ops on existing documents without ifVersion')
    cmd('export', cmd_export, 'print or save every document as a backup file').add_argument('file', nargs='?')
    s = cmd('import', cmd_import, 'add the documents of a backup file (.json or .json.gz)')
    s.add_argument('file')
    s.add_argument('--overwrite', action='store_true', help='also replace documents that already exist')
    s = cmd('backup', cmd_backup, 'save a dated backup in data/backups and keep the newest ones')
    s.add_argument('--dir')
    s.add_argument('--keep', type=int, default=30)
    s = cmd('init', cmd_init, 'create the database and data/laps.env')
    s.add_argument('--tz', help='your time zone, e.g. Asia/Tashkent')
    s.add_argument('--url', help='the page address, e.g. https://laps.example.com')
    s = cmd('password', cmd_password, 'set the sign-in password')
    s.add_argument('--stdin', action='store_true', help='read it from stdin')
    s.add_argument('--generate', action='store_true', help='make a random one and print it')
    s = cmd('serve', cmd_serve, 'run the web server')
    s.add_argument('--host')
    s.add_argument('--port', type=int)
    cmd('doctor', cmd_doctor, 'check the setup').add_argument('--grade', action='store_true', help='also run one real test grade')
    cmd('help', lambda cfg, a: p.print_help(), 'show this help')
    return p


def main(argv=None):
    os.umask(0o077)
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    p = build_parser()
    a = p.parse_args(argv)
    if not hasattr(a, 'fn'):
        p.print_help()
        return 0
    cfg = config.Config()
    try:
        a.fn(cfg, a)
        return 0
    except lapsdb.DbError as e:
        out({'ok': False, 'error': e.as_dict()})
    except Fail as e:
        out({'ok': False, 'error': {'code': e.code, 'message': e.message}})
    except BrokenPipeError:
        return 0
    return 1
