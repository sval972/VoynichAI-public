import json
import unittest

from tools import E1309 as study


def fixture():
    lines = {1: 'yyy yyy', 2: 'aaa oaa', 3: 'ooo ooo',
             4: 'ooo ooa', 5: 'oaa oaa', 6: 'aaa aao', 7: 'yyy a'}
    return [dict(source_index=10*i, locus=f'f0r.{i}', page='f0r', group='f0', fold=0, line='HIDDEN '+tail)
            for i, tail in lines.items()]


class TargetSideTests(unittest.TestCase):
    def test_symmetric_distance_and_word_length_balance(self):
        rows, _ = study.train.train_tails(fixture(), False)
        slots = study.index_lines(rows, lambda: None)['f0r', 'f0r']
        before, after = study.matched_pools(slots, 4, 3)
        self.assertEqual([r[:3] for r in before], [(2, 20, 1), (2, 20, 2), (3, 10, 1)])
        self.assertEqual([r[:3] for r in after], [(2, 60, 1), (2, 60, 2), (3, 70, 1)])

    def test_duplicate_label_removes_both_lines_at_distance(self):
        frame = fixture()
        frame.append(dict(frame[5], source_index=1000, locus='f0r.06'))
        rows, _ = study.train.train_tails(frame, True)
        slots = study.index_lines(rows, lambda: None)['f0r', 'f0r']
        before, after = study.matched_pools(slots, 4, 3)
        self.assertEqual([r[:3] for r in before], [(3, 10, 1)])
        self.assertEqual([r[:3] for r in after], [(3, 70, 1)])

    def test_nearest_distance_and_total_cap(self):
        def row(n):
            return dict(source_index=n), [tuple('aaa')]*20

        slots = {n: row(n) for n in (1, 2, 3, 4, 5, 6, 7)}
        before, after = study.matched_pools(slots, 4, 3)
        self.assertEqual([r[0] for r in before], [2]*20+[3]*4)
        self.assertEqual([r[0] for r in after], [2]*20+[3]*4)
        self.assertEqual([r[2] for r in after[-4:]], [1, 2, 3, 4])

    def test_both_phases_retain_donor_and_change_only_bridge_pool(self):
        results = []
        for audit in (False, True):
            rows, excluded = study.train.train_tails(fixture(), audit)
            old, pairs = study.train.prepare(rows, excluded, lambda: None)
            result, selected = study.prepare(old, pairs, rows, lambda: None)
            row, jobs = next((r, j) for r, j in selected if r['locus'] == 'f0r.4')
            self.assertEqual(jobs['before'][:3], jobs['after'][:3])
            self.assertEqual(row['ordered_flags'], dict(before=True, after=False))
            self.assertEqual(row['matched_size'], 3)
            results.append(result)
        self.assertEqual(results[0], results[1])
        study.base.near(results[1], json.loads(json.dumps(results[0])), 'owned round trip')


if __name__ == '__main__':
    unittest.main()
