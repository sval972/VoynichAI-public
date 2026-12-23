import unittest

from tools import E1243 as study


def row(word, prev='q', fold=0, terminal=False):
    return dict(word=tuple(word), previous=prev, fold=fold, terminal=terminal)


class DistalOnsetTests(unittest.TestCase):
    def test_distal_information_changes_only_full_model(self):
        a, b = row('aodtke'), row('rodtfe')
        model = study.fit([a]*4 + [b]*4, False)
        expected = study.fit([a]*4 + [b]*4, True)
        self.assertEqual(model, expected)
        probs_a, support_a = study.predict(a, model)
        probs_b, _ = study.predict(b, model)
        self.assertEqual(probs_a[:2], probs_b[:2])
        self.assertGreater(probs_a[2], probs_a[1])
        self.assertEqual(support_a, [8, 8, 4])

    def test_unseen_full_context_uses_fourth_and_normalizes(self):
        model = study.fit([row('aodtke')]*4, False)
        probabilities = []
        for glyph in study.base.UNITS:
            probabilities.append(study.predict(row((glyph, 'o', 'd', 't', 'f', 'e')), model)[0])
        for i in range(3):
            self.assertAlmostEqual(sum(p[i] for p in probabilities), 1.)
        self.assertTrue(all(p[1] == p[2] for p in probabilities))

    def test_support_uses_only_other_folds(self):
        frame = [dict(source_index=i, locus=f'L{i}', page=f'f{20+i}', group=f'f{20+i}', fold=i,
                      line=text) for i, text in enumerate(('q aodtke k', 'q rodtfe k'))]
        for audit in (False, True):
            _, _, result = study.prepare(frame, audit)
            self.assertEqual(result['support'], dict(eligible=2, supported=0, groups=0, passes=False))
