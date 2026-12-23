import unittest

from tools import E1306 as study


class VisibleTailTests(unittest.TestCase):
    def frame(self):
        return [dict(source_index=10*i, locus=f'f0r.{i}', page='f0r', group='f0', fold=0, line=text)
                for i, text in enumerate(('UNAVAILABLE aaa oaa', 'HIDDEN ooo ooo', 'PRIVATE ooo ooa'), 1)]

    def test_first_words_cannot_supply_donor_target_or_context(self):
        frame = self.frame()
        a, b = [study.train_tails(frame, audit) for audit in (False, True)]
        self.assertEqual(a, b)
        rows, excluded = a
        self.assertFalse(excluded)
        cases, layout = study.visible_targets(rows, lambda: None)
        self.assertEqual(layout['WITH_PREVIOUS_LABEL'], 2)
        entry, target, context, _, donors = cases[0]
        self.assertEqual((entry['locus'], entry['previous_locus'], entry['word_index']), ('f0r.3', 'f0r.2', 2))
        self.assertEqual((target, context), (tuple('ooa'), 'o'))
        self.assertEqual(donors, [tuple('aaa'), tuple('oaa')])
        result, pairs = study.prepare(rows, excluded, lambda: None)
        self.assertEqual(result['support']['pairs'], 1)
        self.assertTrue(pairs[0][0]['bridge'])

    def test_duplicate_slots_and_missing_previous_label(self):
        frame = self.frame()
        duplicate = dict(frame[1], locus='f0r.02', source_index=77)
        rows, _ = study.train_tails([*frame, duplicate], False)
        cases, layout = study.visible_targets(rows, lambda: None)
        self.assertEqual(cases, [])
        self.assertEqual(layout['AMBIGUOUS_NUMERIC_LINE'], 2)
        self.assertEqual(layout['NO_PREVIOUS_LABEL'], 2)

    def test_order_and_cap_are_fixed_before_scoring(self):
        def row(i, words):
            return dict(source_index=i, locus=f'f0r.{i}', page='f0r', group='f0', fold=0), words

        old = row(1, [tuple('aaa')]*25)
        newer = row(2, [tuple('ooo')]*25)
        predecessor = row(3, [tuple('yyy')])
        target = row(4, [tuple('oao'), tuple('aoo')])
        cases, _ = study.visible_targets([old, newer, predecessor, target], lambda: None)
        last, = [c for c in cases if c[0]['locus'] == 'f0r.4']
        self.assertEqual(last[-1], [tuple('ooo')]*24)


if __name__ == '__main__':
    unittest.main()
