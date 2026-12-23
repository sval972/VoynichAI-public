from itertools import product
import unittest
from unittest.mock import patch

from tools import E1248 as margins
from tools import E1250 as study


def fixture(avoid=False, pages=12):
    frame = []
    for i in range(pages):
        page = f'f{i+20}r'
        for marked in ([1, 0, 1, 0] if avoid else [1, 1, 0, 0]):
            index = len(frame)
            frame.append(dict(source_index=index, page=page, group=page[:-1], fold=i % 5,
                              locus=f'{page}.{index}', line='o qa o' if marked else 'o a o'))
    return margins.prepare(frame, False, lambda: None)


class TestRetention(unittest.TestCase):
    def test_paths_exhaustively(self):
        for length in range(1, 8):
            for links in product((False, True), repeat=length-1):
                for marked in range(length+1):
                    self.assertEqual(study.path_counts(links, marked), study.exhaustive_counts(links, marked))

    def test_within_line_pair_is_not_scored_or_skipped(self):
        rows = [dict(source_index=i, position=j, locus=f'l{i}', q=q)
                for i, j, q in [(10, 1, True), (10, 2, False), (30, 1, True), (45, 1, True)]]
        ranks = {10: 0, 20: 1, 30: 2, 45: 3}
        value = study.cell(list(reversed(rows)), ranks, False)
        self.assertEqual(value['admitted_line_gaps'], [0, 2, 1])
        self.assertEqual(value['observed'], 1)
        self.assertEqual(value['counts'], [[0, 1], [1, 2], [2, 1]])

    def test_over_cap_and_constant(self):
        rows = [dict(source_index=i, position=1, locus=f'l{i}', q=i < 3) for i in range(6)]
        ranks = {i: i for i in range(6)}
        with patch.object(margins, 'CHOICE_CAP', 19):
            self.assertEqual(study.cell(rows, ranks, False)['status'], 'OVER_CAP')
        for row in rows:
            row['q'] = False
        self.assertEqual(study.cell(rows, ranks, True)['status'], 'CONSTANT')

    def test_terminal_uses_real_preceding_y(self):
        frame = [dict(source_index=i, page='f25r', group='f25', fold=0,
                      locus=f'f25r.{i}', line=line) for i, line in enumerate(('o oy qa', 'o o a'))]
        archive = margins.prepare(frame, False, lambda: None)
        result = study.prepare(archive, True, lambda: None)
        keys = [part['key'] for part in result['pages'][0]['components']]
        self.assertIn([['a'], 'LAST', False, None], keys)
        self.assertIn([['a'], 'LAST', True, None], keys)

    def test_avoidance_and_support_stop(self):
        prepared = {view: study.prepare(fixture(avoid=True), False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(prepared)[0], 'AVOIDANCE_SUPPORTED')
        prepared = {view: study.prepare(fixture(pages=10), False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(prepared), ('UNASSESSABLE_RETENTION_SUPPORT', {}))
        self.assertTrue(all('effect' not in r for r in prepared.values()))


if __name__ == '__main__':
    unittest.main()
