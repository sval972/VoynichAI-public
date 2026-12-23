import hashlib
import json
import unittest

from tools import E1290 as study


class PredecessorPageTests(unittest.TestCase):
    def setUp(self):
        examples = [
            ('f0r.1', 'f0r', 'aaa ooo', None),
            ('f0r.3', 'f0r', 'aao aao', None),
            ('f0r.4', 'f0r', 'aaa aya', 'f0r.3'),
            ('f0r.5', 'f0r', 'oao oao', None),
            ('f0v.1', 'f0v', 'oyo oyo', None),
        ]
        self.frame = [dict(source_index=10*i, locus=locus, page=page, group='f0', fold=0, line=text)
                      for i, (locus, page, text, _) in enumerate(examples)]
        self.geometry = [dict({k: row[k] for k in study.prior.identity.IDENTITY}, analysis_role='train',
                              predecessor_locus=ex[-1]) for row, ex in zip(self.frame, examples)]
        rows, _ = study.base.project(self.frame, False)
        for row in rows:
            events = row.pop('events')
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            row.update(events=len(events), event_sha256=digest)
        self.aged = {'rows': rows}
        self.split = {'f0': {'split': 'train', 'pages': ['f0r', 'f0v']}}
        self.folds = {'f0': 0}

    def test_only_earlier_admitted_page_words_are_donors(self):
        a, b = [study.prepare(self.frame, self.geometry, self.aged, self.split, self.folds,
                              1, audit, lambda: None) for audit in (False, True)]
        self.assertEqual(a, b)
        result, cases = a
        self.assertEqual(result['verified_pairs'], [['f0r.3', 'f0r.4']])
        self.assertEqual(result['donor_links'], [['f0r.3', 'f0r.4', ['f0r.1']]])
        self.assertEqual(result['support']['cases'], 1)
        self.assertFalse(result['support']['passes'])
        _, target, boundary, near, page = cases[0]
        self.assertEqual((target, boundary), (tuple('aya'), 'a'))
        self.assertEqual(near, [tuple('aao')]*2)
        self.assertEqual(page, [tuple('aaa'), tuple('ooo')])

    def test_duplicate_numeric_slots_and_missing_geometry(self):
        admitted, _ = study.base.project(self.frame, False)
        admitted = {r['locus']: r for r in admitted}
        duplicate = dict(self.geometry[0], locus='f0r.01')
        expected = ([('f0r.3', 'f0r.4')], [('f0r.3', 'f0r.4', [])])
        for audit in (False, True):
            actual = study.donor_links([*self.geometry, duplicate], admitted, self.split, self.folds, audit)
            self.assertEqual(actual, expected)
        with self.assertRaises(AssertionError):
            study.prepare(self.frame, self.geometry, self.aged, self.split, self.folds, 2, False, lambda: None)


if __name__ == '__main__':
    unittest.main()
