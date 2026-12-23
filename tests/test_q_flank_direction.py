from collections import Counter
from itertools import product
import unittest

from tools import E1248 as margins
from tools import E1249 as study


def fixture(reverse=False, count=12):
    texts = ('oy a qd oy', 'o qa d o') if reverse else ('oy qa d oy', 'o a qd o')
    lines = []
    for i in range(count):
        page = f'f{i+20}r'
        for text in texts:
            index = len(lines)
            lines.append(dict(source_index=index, page=page, group=page[:-1],
                              fold=i % 5, locus=f'{page}.{index}', line=text))
    return margins.prepare(lines, False, lambda: None)


class TestFlankDirection(unittest.TestCase):
    def test_joint_enumeration_with_parallel_edges(self):
        edges = [(1, ('a',), True, 1), (1, ('a',), False, 0), (1, ('b',), False, 1),
                 (2, ('a',), False, 1), (2, ('b',), True, 0)]
        flanks = [(True, True), (False, True), (False, False), (False, True), (True, False)]
        fixed, components = margins.components(edges)
        self.assertFalse(fixed)
        ids, totals = components[0]
        lines, _ = margins.choices(ids, edges, totals, 0)
        forms, _ = margins.choices(ids, edges, totals, 1)
        direct = Counter()
        for marks in product((0, 1), repeat=len(ids)):
            assigned = {v: sum(marks[i] for i in ids if v in edges[i][:2]) for v in totals}
            if assigned == totals:
                direct[tuple(sum(marks[i]*flanks[i][d] for i in ids) for d in (0, 1))] += 1
        self.assertEqual(sum(direct.values()), 3)
        for audit in (False, True):
            observed, counts = study.joint(ids, edges, flanks, totals, lines, forms, audit)
            self.assertEqual(observed, [1, 2])
            self.assertEqual(counts, [[p, f, n] for (p, f), n in sorted(direct.items())])

    def test_shared_reference_with_unequal_score_support(self):
        result = study.effect([dict(observed=[2, 0], counts=[[2, 0, 1], [0, 1, 2]])], lambda: None)
        self.assertEqual(result['upper']['exact'], '1/2')
        self.assertEqual(result['shared_mean']['exact'], '1/2')
        self.assertEqual(result['ratios']['preceding']['exact'], '2')

    def test_reverse_direction(self):
        prepared = {view: study.prepare(fixture(reverse=True), False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(prepared, lambda: None)[0], 'FOLLOWING_DIRECTION_SUPPORTED')

    def test_gate_blocks_scoring(self):
        prepared = {view: study.prepare(fixture(count=10), False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(prepared, lambda: None), ('UNASSESSABLE_DIRECTION_SUPPORT', {}))
        self.assertTrue(all('effect' not in r for r in prepared.values()))

    def test_adjacency_and_terminal_flags(self):
        archive = fixture(count=1)
        rows = archive['pages'][0]['slots']
        actual = study.project(rows)
        self.assertEqual(actual[0, 1], (True, False))
        self.assertEqual(actual[0, 2], (False, True))
        self.assertEqual(actual[0, 3], (False, False))
        with self.assertRaises(AssertionError):
            study.project([r for r in rows if (r['source_index'], r['position']) != (0, 2)])


if __name__ == '__main__':
    unittest.main()
