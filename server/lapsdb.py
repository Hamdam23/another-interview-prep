"""Interview Laps storage: JSON documents in one SQLite file.

Paths work like Firestore paths: collection/doc, collection/doc/collection/doc, ...
The page uses meta/state, meta/imports, srs/{qid} and laps/{lap}/attempts/{qid}.

A write is a list of ops, applied together in one transaction or not at all:
  set     replaces the document, or creates it
  update  merges into an existing document: nested maps merge, arrays and other values
          are replaced, and {"__delete__": true} as a value removes that field
  delete  removes the document
Each op can carry ifVersion, the version the writer last read (0 means "must not exist").

Every document has a version that goes up by one with each op and keeps counting after a
delete, so newer is always told from older. Each write is also logged in `changes`, which the
web server tails to push live updates to open pages, including writes made from the CLI.
"""
import json
import math
import re
import sqlite3
import threading
import time
from datetime import datetime, timedelta, timezone

MAX_OPS = 50
MAX_DOC_BYTES = 1000000
MAX_DEPTH = 32
DELETE = '__delete__'
BACKUP_FORMAT = 'interview-laps-backup/1'
SEGMENT = re.compile(r'^[A-Za-z0-9_.\-]{1,128}$')

SCHEMA = """
CREATE TABLE IF NOT EXISTS docs (
  path TEXT PRIMARY KEY,
  coll TEXT NOT NULL,
  id TEXT NOT NULL,
  data TEXT,
  version INTEGER NOT NULL,
  updated_at TEXT NOT NULL
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS docs_by_coll ON docs (coll);
CREATE TABLE IF NOT EXISTS changes (
  seq INTEGER PRIMARY KEY AUTOINCREMENT,
  path TEXT NOT NULL,
  version INTEGER NOT NULL,
  at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS idem (
  key TEXT PRIMARY KEY,
  result TEXT NOT NULL,
  at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (
  k TEXT PRIMARY KEY,
  v TEXT NOT NULL
);
PRAGMA user_version = 1;
"""


class DbError(Exception):
    STATUS = {'invalid_argument': 400, 'not_found': 404, 'conflict': 409, 'needs_version': 409, 'too_large': 413}

    def __init__(self, code, message, index=None):
        Exception.__init__(self, message)
        self.code = code
        self.message = message
        self.index = index

    @property
    def status(self):
        return self.STATUS.get(self.code, 400)

    def as_dict(self):
        d = {'code': self.code, 'message': self.message}
        if self.index is not None:
            d['index'] = self.index
        return d


def now_iso(dt=None):
    dt = dt or datetime.now(timezone.utc)
    return dt.isoformat(timespec='milliseconds').replace('+00:00', 'Z')


def parse_path(path, kind):
    """Split a document ('doc') or collection ('coll') path into its segments."""
    if not isinstance(path, str) or not path:
        raise DbError('invalid_argument', 'path must be a non-empty string')
    parts = path.split('/')
    if len(parts) > 16 or any(not SEGMENT.match(p) or p in ('.', '..') for p in parts):
        raise DbError('invalid_argument', 'bad path: %s' % path[:200])
    if kind == 'doc' and len(parts) % 2:
        raise DbError('invalid_argument', 'not a document path (collection/id): %s' % path)
    if kind == 'coll' and not len(parts) % 2:
        raise DbError('invalid_argument', 'not a collection path: %s' % path)
    return parts


def natural_key(s):
    """Sort key that puts 2.9 before 2.10."""
    return [(0, int(t), '') if t.isdigit() else (1, 0, t) for t in re.split(r'(\d+)', s) if t]


def is_delete(v):
    return isinstance(v, dict) and len(v) == 1 and v.get(DELETE) is True


def clean(v, depth=0):
    """Check that v is plain JSON; drop {"__delete__": true} markers, which mean nothing outside update."""
    if depth > MAX_DEPTH:
        raise DbError('invalid_argument', 'data is nested too deeply')
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if not isinstance(k, str):
                raise DbError('invalid_argument', 'field names must be strings')
            if not is_delete(x):
                out[k] = clean(x, depth + 1)
        return out
    if isinstance(v, list):
        return [clean(x, depth + 1) for x in v]
    if v is None or isinstance(v, (bool, str, int)):
        return v
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            raise DbError('invalid_argument', 'numbers must be finite')
        return v
    raise DbError('invalid_argument', 'unsupported value: %s' % type(v).__name__)


def merge(base, patch, depth=0):
    """Deep-merge patch into base: maps merge, everything else is replaced."""
    if depth > MAX_DEPTH:
        raise DbError('invalid_argument', 'data is nested too deeply')
    out = dict(base)
    for k, v in patch.items():
        if not isinstance(k, str):
            raise DbError('invalid_argument', 'field names must be strings')
        if is_delete(v):
            out.pop(k, None)
        elif isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = merge(out[k], v, depth + 1)
        else:
            out[k] = clean(v, depth + 1)
    return out


def _doc(path, row):
    doc_id = path.rsplit('/', 1)[-1]
    if row is None:
        return {'path': path, 'id': doc_id, 'exists': False, 'version': 0, 'data': None, 'updatedAt': None}
    data, version, updated = row
    return {'path': path, 'id': doc_id, 'exists': data is not None, 'version': version,
            'data': json.loads(data) if data is not None else None, 'updatedAt': updated}


class Store:
    """The database. Safe to share between threads: each thread gets its own connection."""

    def __init__(self, path):
        self.path = path
        self._local = threading.local()
        self._listeners = []
        self.conn().executescript(SCHEMA)

    # connections
    def connect(self):
        c = sqlite3.connect(self.path, timeout=15, isolation_level=None)
        c.execute('PRAGMA busy_timeout = 15000')
        c.execute('PRAGMA journal_mode = WAL')
        c.execute('PRAGMA synchronous = NORMAL')
        return c

    def conn(self):
        c = getattr(self._local, 'conn', None)
        if c is None:
            c = self._local.conn = self.connect()
        return c

    def close_thread(self):
        c = getattr(self._local, 'conn', None)
        if c is not None:
            self._local.conn = None
            c.close()

    def on_write(self, fn):
        self._listeners.append(fn)

    def _notify(self):
        for fn in self._listeners:
            try:
                fn()
            except Exception:
                pass

    @staticmethod
    def _seq(c):
        row = c.execute("SELECT seq FROM sqlite_sequence WHERE name = 'changes'").fetchone()
        return row[0] if row else 0

    def _read(self, fn):
        c = self.conn()
        c.execute('BEGIN')
        try:
            return fn(c)
        finally:
            c.execute('COMMIT')

    # reads
    def get(self, path, with_seq=False):
        parse_path(path, 'doc')
        row, seq = self._read(lambda c: (
            c.execute('SELECT data, version, updated_at FROM docs WHERE path = ?', (path,)).fetchone(), self._seq(c)))
        doc = _doc(path, row)
        return (doc, seq) if with_seq else doc

    def list(self, coll, limit=1000, with_seq=False):
        parse_path(coll, 'coll')
        limit = max(1, min(int(limit), 5000))
        rows, seq = self._read(lambda c: (c.execute(
            'SELECT path, data, version, updated_at FROM docs WHERE coll = ? AND data IS NOT NULL',
            (coll,)).fetchall(), self._seq(c)))
        docs = sorted((_doc(p, (d, v, u)) for p, d, v, u in rows), key=lambda d: natural_key(d['id']))[:limit]
        return (docs, seq) if with_seq else docs

    def counts(self):
        """Documents per collection."""
        return dict(self.conn().execute(
            'SELECT coll, COUNT(*) FROM docs WHERE data IS NOT NULL GROUP BY coll').fetchall())

    def seq(self):
        return self._seq(self.conn())

    # writes
    def write(self, ops, strict=False, idempotency_key=None, max_ops=MAX_OPS):
        """Apply ops atomically. strict: ops on an existing document must carry ifVersion."""
        if not isinstance(ops, list) or not ops:
            raise DbError('invalid_argument', 'ops must be a non-empty list')
        if max_ops and len(ops) > max_ops:
            raise DbError('invalid_argument', 'at most %d ops in one write' % max_ops)
        if idempotency_key is not None and (not isinstance(idempotency_key, str) or not 0 < len(idempotency_key) <= 200):
            raise DbError('invalid_argument', 'idempotencyKey must be a string of 1 to 200 characters')
        c = self.conn()
        c.execute('BEGIN IMMEDIATE')
        try:
            if idempotency_key:
                row = c.execute('SELECT result FROM idem WHERE key = ?', (idempotency_key,)).fetchone()
                if row:
                    c.execute('ROLLBACK')
                    return json.loads(row[0])
            result = self._apply(c, ops, strict)
            if idempotency_key:
                c.execute('INSERT INTO idem (key, result, at) VALUES (?, ?, ?)',
                          (idempotency_key, json.dumps(result, ensure_ascii=False), time.time()))
            c.execute('COMMIT')
        except BaseException:
            if c.in_transaction:
                c.execute('ROLLBACK')
            raise
        self._notify()
        return result

    def _apply(self, c, ops, strict):
        staged, order, results = {}, [], []
        for i, op in enumerate(ops):
            try:
                results.append(self._apply_one(c, op, strict, staged, order))
            except DbError as e:
                e.index = i
                raise
        now = now_iso()
        docs = []
        for path in order:
            data, version = staged[path]
            parts = path.split('/')
            text = None if data is None else json.dumps(data, ensure_ascii=False, separators=(',', ':'))
            c.execute('INSERT OR REPLACE INTO docs (path, coll, id, data, version, updated_at) VALUES (?, ?, ?, ?, ?, ?)',
                      (path, '/'.join(parts[:-1]), parts[-1], text, version, now))
            c.execute('INSERT INTO changes (path, version, at) VALUES (?, ?, ?)', (path, version, now))
            docs.append({'path': path, 'id': parts[-1], 'exists': data is not None, 'version': version,
                         'data': data, 'updatedAt': now})
        return {'ok': True, 'results': results, 'docs': docs, 'seq': self._seq(c)}

    def _apply_one(self, c, op, strict, staged, order):
        if not isinstance(op, dict):
            raise DbError('invalid_argument', 'each op must be an object')
        unknown = set(op) - {'op', 'path', 'data', 'ifVersion'}
        if unknown:
            raise DbError('invalid_argument', 'unknown op field: %s' % ', '.join(sorted(unknown)))
        kind, path, if_version = op.get('op'), op.get('path'), op.get('ifVersion')
        if kind not in ('set', 'update', 'delete'):
            raise DbError('invalid_argument', 'op must be set, update or delete')
        parse_path(path, 'doc')
        if if_version is not None and (isinstance(if_version, bool) or not isinstance(if_version, int) or if_version < 0):
            raise DbError('invalid_argument', 'ifVersion must be a whole number')
        if path in staged:
            data, version = staged[path]
        else:
            row = c.execute('SELECT data, version FROM docs WHERE path = ?', (path,)).fetchone()
            data = json.loads(row[0]) if row and row[0] is not None else None
            version = row[1] if row else 0
        exists = data is not None
        if if_version is not None:
            if if_version != (version if exists else 0):
                raise DbError('conflict', ('%s is at version %d, not %d: read it again' % (path, version, if_version))
                              if exists else ('%s does not exist (ifVersion %d)' % (path, if_version)))
        elif strict and exists:
            raise DbError('needs_version', '%s already exists (version %d): read it and pass ifVersion' % (path, version))

        if kind == 'set':
            if not isinstance(op.get('data'), dict):
                raise DbError('invalid_argument', 'set needs data, an object')
            new = clean(op['data'])
        elif kind == 'update':
            if not isinstance(op.get('data'), dict):
                raise DbError('invalid_argument', 'update needs data, an object')
            if not exists:
                raise DbError('not_found', '%s does not exist: use set to create it' % path)
            new = merge(data, op['data'])
        else:
            if 'data' in op:
                raise DbError('invalid_argument', 'delete takes no data')
            if not exists:
                return {'op': kind, 'path': path, 'version': version, 'exists': False}
            new = None
        if new is not None and len(json.dumps(new, ensure_ascii=False).encode('utf-8')) > MAX_DOC_BYTES:
            raise DbError('too_large', '%s would be over %d bytes' % (path, MAX_DOC_BYTES))
        version += 1
        staged[path] = (new, version)
        if path not in order:
            order.append(path)
        return {'op': kind, 'path': path, 'version': version, 'exists': new is not None}

    # live updates
    def changes_since(self, seq, limit=500):
        return self.conn().execute('SELECT seq, path, version FROM changes WHERE seq > ? ORDER BY seq LIMIT ?',
                                   (seq, limit)).fetchall()

    def stream_start(self, since):
        """Where a change stream whose reader last saw `since` picks up: (from_seq, resumed).
        Not resumed means the reader may have missed changes and should read everything again."""
        c = self.conn()
        cur = self._seq(c)
        if since is None or since > cur:
            return cur, False
        if since == cur:
            return cur, True
        oldest = c.execute('SELECT MIN(seq) FROM changes').fetchone()[0]
        if oldest is None or since < oldest - 1:
            return cur, False
        return since, True

    def prune(self, keep_days=30, keep_rows=2000):
        """Forget old change-log rows and idempotency keys. Documents are never touched."""
        c = self.conn()
        c.execute('BEGIN IMMEDIATE')
        try:
            cutoff = now_iso(datetime.now(timezone.utc) - timedelta(days=keep_days))
            c.execute('DELETE FROM changes WHERE at < ? AND seq <= ?', (cutoff, self._seq(c) - keep_rows))
            c.execute('DELETE FROM idem WHERE at < ?', (time.time() - 86400,))
            c.execute('COMMIT')
        except BaseException:
            if c.in_transaction:
                c.execute('ROLLBACK')
            raise

    # settings (password hash, cookie key)
    def setting(self, key, default=None):
        row = self.conn().execute('SELECT v FROM settings WHERE k = ?', (key,)).fetchone()
        return row[0] if row else default

    def set_setting(self, key, value):
        self.conn().execute('INSERT OR REPLACE INTO settings (k, v) VALUES (?, ?)', (key, value))

    # backup and restore, in the page's backup format
    def export(self):
        rows = self.conn().execute('SELECT path, data FROM docs WHERE data IS NOT NULL').fetchall()
        rows.sort(key=lambda r: natural_key(r[0]))
        return {'format': BACKUP_FORMAT, 'exportedAt': now_iso(), 'docs': {p: json.loads(d) for p, d in rows}}

    def import_backup(self, backup, overwrite=False):
        """Write the backup's documents: missing ones only, or all of them with overwrite."""
        if not isinstance(backup, dict) or backup.get('format') != BACKUP_FORMAT or not isinstance(backup.get('docs'), dict):
            raise DbError('invalid_argument', 'not an Interview Laps backup (format %s)' % BACKUP_FORMAT)
        items = list(backup['docs'].items())
        for path, data in items:
            parse_path(path, 'doc')
            if not isinstance(data, dict):
                raise DbError('invalid_argument', '%s: data must be an object' % path)
        c = self.conn()
        c.execute('BEGIN IMMEDIATE')
        try:
            have = {p for (p,) in c.execute('SELECT path FROM docs WHERE data IS NOT NULL')}
            ops = [{'op': 'set', 'path': p, 'data': d} for p, d in items if overwrite or p not in have]
            seq = self._apply(c, ops, False)['seq'] if ops else self._seq(c)
            c.execute('COMMIT')
        except BaseException:
            if c.in_transaction:
                c.execute('ROLLBACK')
            raise
        if ops:
            self._notify()
        return {'written': len(ops), 'kept': len(items) - len(ops), 'seq': seq}
