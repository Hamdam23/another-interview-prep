import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import lapsdb  # noqa: E402
from lapsdb import DbError  # noqa: E402


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.db = lapsdb.Store(os.path.join(self.dir.name, 'laps.db'))

    def tearDown(self):
        self.db.close_thread()
        self.dir.cleanup()

    def code(self, fn, *args, **kw):
        with self.assertRaises(DbError) as cm:
            fn(*args, **kw)
        return cm.exception.code

    def test_set_get_and_versions(self):
        self.assertFalse(self.db.get('meta/state')['exists'])
        r = self.db.write([{'op': 'set', 'path': 'meta/state', 'data': {'lap': 1}}])
        self.assertEqual(r['results'][0]['version'], 1)
        self.assertEqual(r['docs'][0]['data'], {'lap': 1})
        d = self.db.get('meta/state')
        self.assertEqual((d['exists'], d['version'], d['data']), (True, 1, {'lap': 1}))

    def test_update_merges_maps_replaces_arrays_and_deletes(self):
        self.db.write([{'op': 'set', 'path': 'laps/1/attempts/2.4', 'data': {
            'qid': '2.4', 'wrong': ['a', 'b'], 'reviews': {'r1': {'score': 3}},
            'followUps': {'f1': {'text': 't', 'done': False}}, 'note': 'x'}}])
        self.db.write([{'op': 'update', 'path': 'laps/1/attempts/2.4', 'data': {
            'wrong': ['c'], 'reviews': {'r2': {'score': 7}}, 'followUps': {'f1': {'done': True, 'doneAt': '2026-12-07'}},
            'note': {'__delete__': True}, 'answerNote': None}}])
        d = self.db.get('laps/1/attempts/2.4')['data']
        self.assertEqual(d['wrong'], ['c'])
        self.assertEqual(d['reviews'], {'r1': {'score': 3}, 'r2': {'score': 7}})
        self.assertEqual(d['followUps']['f1'], {'text': 't', 'done': True, 'doneAt': '2026-12-07'})
        self.assertNotIn('note', d)
        self.assertIn('answerNote', d)
        self.assertIsNone(d['answerNote'])

    def test_set_drops_delete_markers(self):
        self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 1, 'y': {'__delete__': True}}}])
        self.assertEqual(self.db.get('a/b')['data'], {'x': 1})

    def test_update_missing_is_not_found(self):
        self.assertEqual(self.code(self.db.write, [{'op': 'update', 'path': 'a/b', 'data': {'x': 1}}]), 'not_found')

    def test_if_version(self):
        self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 1}}])
        self.assertEqual(self.code(self.db.write, [{'op': 'update', 'path': 'a/b', 'ifVersion': 2, 'data': {'x': 2}}]), 'conflict')
        self.db.write([{'op': 'update', 'path': 'a/b', 'ifVersion': 1, 'data': {'x': 2}}])
        self.assertEqual(self.db.get('a/b')['version'], 2)
        self.assertEqual(self.code(self.db.write, [{'op': 'set', 'path': 'a/b', 'ifVersion': 0, 'data': {}}]), 'conflict')
        self.db.write([{'op': 'set', 'path': 'a/c', 'ifVersion': 0, 'data': {}}])

    def test_strict_needs_version_on_existing(self):
        self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 1}}], strict=True)
        for op in ({'op': 'set', 'path': 'a/b', 'data': {}}, {'op': 'update', 'path': 'a/b', 'data': {}},
                   {'op': 'delete', 'path': 'a/b'}):
            self.assertEqual(self.code(self.db.write, [op], strict=True), 'needs_version')
        self.db.write([{'op': 'update', 'path': 'a/b', 'ifVersion': 1, 'data': {'y': 2}}], strict=True)

    def test_delete_keeps_counting_versions(self):
        self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 1}}])
        self.db.write([{'op': 'delete', 'path': 'a/b'}])
        d = self.db.get('a/b')
        self.assertEqual((d['exists'], d['version']), (False, 2))
        self.assertEqual(self.db.list('a'), [])
        r = self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 3}}])
        self.assertEqual(r['results'][0]['version'], 3)
        r = self.db.write([{'op': 'delete', 'path': 'a/zz'}])
        self.assertEqual(r['results'][0], {'op': 'delete', 'path': 'a/zz', 'version': 0, 'exists': False})

    def test_batch_is_atomic(self):
        with self.assertRaises(DbError) as cm:
            self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 1}},
                           {'op': 'update', 'path': 'a/missing', 'data': {'x': 1}}])
        self.assertEqual(cm.exception.index, 1)
        self.assertFalse(self.db.get('a/b')['exists'])
        self.assertEqual(self.db.seq(), 0)

    def test_same_path_twice_in_one_batch(self):
        r = self.db.write([{'op': 'set', 'path': 'a/b', 'data': {'x': 1}},
                           {'op': 'update', 'path': 'a/b', 'data': {'y': 2}}])
        self.assertEqual([x['version'] for x in r['results']], [1, 2])
        self.assertEqual(len(r['docs']), 1)
        self.assertEqual(self.db.get('a/b')['data'], {'x': 1, 'y': 2})

    def test_idempotency_key(self):
        op = [{'op': 'update', 'path': 'a/b', 'data': {'n': 1}}]
        self.db.write([{'op': 'set', 'path': 'a/b', 'data': {}}])
        r1 = self.db.write(op, idempotency_key='k1')
        r2 = self.db.write(op, idempotency_key='k1')
        self.assertEqual(r1, r2)
        self.assertEqual(self.db.get('a/b')['version'], 2)

    def test_bad_input(self):
        for path in ('', 'a', 'a/b/c', 'a//b', '../b', 'a/..', 'a/b c', 'a/' + 'x' * 200):
            self.assertEqual(self.code(self.db.get, path), 'invalid_argument', path)
        bad_ops = [[], [{'op': 'nope', 'path': 'a/b'}], [{'op': 'set', 'path': 'a/b', 'data': []}],
                   [{'op': 'set', 'path': 'a/b', 'data': {}, 'extra': 1}],
                   [{'op': 'set', 'path': 'a/b', 'data': {'x': float('nan')}}],
                   [{'op': 'set', 'path': 'a/b', 'data': {}, 'ifVersion': -1}],
                   [{'op': 'set', 'path': 'a/b', 'data': {}}] * 51]
        for ops in bad_ops:
            self.assertEqual(self.code(self.db.write, ops), 'invalid_argument')
        self.assertEqual(self.code(self.db.write, [{'op': 'set', 'path': 'a/b', 'data': {'x': 'y' * 1100000}}]), 'too_large')

    def test_list_order_and_counts(self):
        ids = ['2.10', '2.9', '2.1', '10.1', '1.2']
        self.db.write([{'op': 'set', 'path': 'laps/1/attempts/' + i, 'data': {'qid': i}} for i in ids])
        self.db.write([{'op': 'set', 'path': 'laps/2/attempts/1.2', 'data': {}}])
        self.assertEqual([d['id'] for d in self.db.list('laps/1/attempts')], ['1.2', '2.1', '2.9', '2.10', '10.1'])
        self.assertEqual(len(self.db.list('laps/1/attempts', limit=2)), 2)
        self.assertEqual(self.db.counts(), {'laps/1/attempts': 5, 'laps/2/attempts': 1})

    def test_changes_and_stream_start(self):
        self.assertEqual(self.db.stream_start(None), (0, False))
        self.db.write([{'op': 'set', 'path': 'a/b', 'data': {}}, {'op': 'set', 'path': 'a/c', 'data': {}}])
        self.db.write([{'op': 'update', 'path': 'a/b', 'data': {'x': 1}}])
        self.assertEqual(self.db.changes_since(0), [(1, 'a/b', 1), (2, 'a/c', 1), (3, 'a/b', 2)])
        self.assertEqual(self.db.changes_since(2), [(3, 'a/b', 2)])
        self.assertEqual(self.db.stream_start(None), (3, False))
        self.assertEqual(self.db.stream_start(1), (1, True))
        self.assertEqual(self.db.stream_start(3), (3, True))
        self.assertEqual(self.db.stream_start(9), (3, False))
        self.db.conn().execute('DELETE FROM changes WHERE seq < 3')
        self.assertEqual(self.db.stream_start(1), (3, False))
        self.assertEqual(self.db.stream_start(2), (2, True))

    def test_export_import(self):
        self.db.write([{'op': 'set', 'path': 'meta/state', 'data': {'lap': 1}},
                       {'op': 'set', 'path': 'srs/1.2', 'data': {'due': '2026-12-08'}}])
        backup = self.db.export()
        self.assertEqual(backup['format'], 'interview-laps-backup/1')
        self.assertEqual(set(backup['docs']), {'meta/state', 'srs/1.2'})
        other = lapsdb.Store(os.path.join(self.dir.name, 'other.db'))
        self.assertEqual(other.import_backup(backup)['written'], 2)
        self.assertEqual(other.get('srs/1.2')['data'], {'due': '2026-12-08'})
        backup['docs']['meta/state'] = {'lap': 2}
        self.assertEqual(other.import_backup(backup)['kept'], 2)
        self.assertEqual(other.get('meta/state')['data'], {'lap': 1})
        other.import_backup(backup, overwrite=True)
        self.assertEqual(other.get('meta/state')['data'], {'lap': 2})
        self.assertEqual(self.code(other.import_backup, {'format': 'x', 'docs': {}}), 'invalid_argument')
        other.close_thread()


if __name__ == '__main__':
    unittest.main()
