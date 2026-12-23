from collections import Counter
from itertools import product
import unittest
from unittest.mock import patch

from tools import E1248 as study


def fixture():
    lines = []
    for i in range(12):
        page = f'f{i+20}r'
        for text in ('oy qa d o', 'o a qd o'):
            index = len(lines)
            lines.append(dict(source_index=index, page=page, group=page[:-1],
                              fold=i % 5, locus=f'{page}.{index}', line=text))
    return lines


def margins(edges, marks):
    result = Counter()
    for (line, form, _, _), value in zip(edges, marks):
        result[line] += value
        result[form] += value
    return result


class TestLineMargin(unittest.TestCase):
    def test_exhaustive_small_graph_with_parallel_edges(self):
        structure = [(1, ('a',), True), (1, ('a',), False), (1, ('b',), False),
                     (2, ('a',), False), (2, ('b',), True), (3, ('b',), True)]
        assignments = list(product((0, 1), repeat=len(structure)))
        for marks in assignments:
            edges = [(*slot, marked) for slot, marked in zip(structure, marks)]
            wanted = margins(edges, marks)
            expected = Counter(sum(row[2]*bit for row, bit in zip(edges, a))
                               for a in assignments if margins(edges, a) == wanted)
            for audit in (False, True):
                fixed, parts = study.allocation(edges, audit, lambda: None)
                observed = {sum(edges[i][2]*edges[i][3] for i in fixed): 1}
                for part in parts:
                    combined = Counter()
                    for old, count in observed.items():
                        for score, n in part['counts']:
                            combined[old+score] += count*n
                    observed = combined
                self.assertEqual(observed, expected, (marks, audit))

    def test_cap_invariant_to_assignments_with_same_margins(self):
        first = [(1, ('a',), True, 1), (1, ('b',), False, 0),
                 (2, ('a',), False, 0), (2, ('b',), False, 1)]
        second = [(l, c, y, 1-q) for l, c, y, q in first]
        with patch.object(study, 'CHOICE_CAP', 3):
            a = study.allocation(first, False, lambda: None)
            b = study.allocation(second, True, lambda: None)
        self.assertEqual(a, b)
        self.assertEqual(a[1][0]['status'], 'OVER_CAP')

    def test_local_avoid_control(self):
        frame = fixture()
        for row in frame:
            row['line'] = 'oy a qd o' if row['line'].startswith('oy') else 'o qa d o'
        result = {view: study.prepare(frame, False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(result)[0], 'LOCAL_AVOID_SUPPORTED')

    def test_support_stop_prevents_effect(self):
        result = {view: study.prepare(fixture()[:20], False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(result), ('UNASSESSABLE_MARGIN_SUPPORT', {}))
        self.assertTrue(all('effect' not in value for value in result.values()))

    def test_exclusions_and_terminal_priority(self):
        frame = fixture()[:1]
        frame[0]['line'] = 'oy q o'
        frame.append(dict(frame[0], source_index=1, line='oy q'))
        frame.append(dict(frame[0], source_index=2, line='oy x o'))
        result = study.prepare(frame, True, lambda: None)
        self.assertEqual([r['role'] for r in result['empty']], ['SECOND', 'LAST'])
        self.assertEqual(result['support']['excluded_lines'], 1)
        self.assertEqual(result['support']['eligible'], 1)


if __name__ == '__main__':
    unittest.main()
