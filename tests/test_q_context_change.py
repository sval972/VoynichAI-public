from itertools import product
import unittest
from unittest.mock import patch

from tools import E1248 as margins
from tools import E1252 as study


def fixture(copy=False, pages=24):
    frame = []
    for i in range(pages):
        page = f'f{i+20}r'
        marks = (False, False, True, True) if copy else (True, False, False, True)
        for after, marked in zip((False, True, False, True), marks):
            index = len(frame)
            first, target = ('oy' if after else 'o'), ('qa' if marked else 'a')
            frame.append(dict(source_index=index, page=page, group=page[:-1], fold=i % 5,
                              locus=f'{page}.{index}', line=f'{first} {target} o'))
    return margins.prepare(frame, False, lambda: None)


class TestContextChange(unittest.TestCase):
    def test_path_counts_agree_for_all_small_context_patterns(self):
        for length in range(1, 7):
            for context in product((False, True), repeat=length):
                for stride in (1, 2):
                    links = [a != b and i % stride == 0 for i, (a, b) in enumerate(zip(context, context[1:]))]
                    for totals in product(range(context.count(False)+1), range(context.count(True)+1)):
                        self.assertEqual(study.path_counts(context, links, totals),
                                         study.assignment_counts(context, links, totals))

    def test_switch_orientation_and_cross_line_dispositions(self):
        slots = [(1, 1, False, False), (1, 2, True, True), (2, 2, False, False),
                 (3, 2, False, True), (4, 2, True, False)]
        rows = [dict(source_index=i, position=j, previous_y=y, q=q, locus=f'l{i}')
                for i, j, y, q in slots]
        result = study.cell(rows, {i: i for i in range(1, 5)}, False)
        self.assertEqual(result['links'], [False, True, False, True])
        self.assertEqual(result['observed'], [0, 1])
        self.assertEqual(result['marked_by_context'], [1, 1])
        self.assertEqual(sum(n for _, _, n in result['counts']), 6)

    def test_cap_depends_on_margins_only(self):
        archive = fixture(pages=1)
        with patch.object(margins, 'CHOICE_CAP', 3):
            a = study.prepare(archive, False, lambda: None)
            b = study.prepare(fixture(copy=True, pages=1), True, lambda: None)
        self.assertEqual(a['support'], b['support'])
        self.assertEqual(a['support']['over_cap'], 1)

    def test_copy_rival_wins_for_retention_control(self):
        result = {view: study.prepare(fixture(copy=True), True, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(result, lambda: None)[0], 'COPY_RETENTION_SUPPORTED')

    def test_gate_blocks_both_aggregate_scores(self):
        result = {view: study.prepare(fixture(pages=8), False, lambda: None) for view in study.base.VIEWS}
        self.assertEqual(study.analyze(result, lambda: None), ('UNASSESSABLE_CONTEXT_CHANGE_SUPPORT', {}))
        self.assertTrue(all('effect' not in value for value in result.values()))


if __name__ == '__main__':
    unittest.main()
