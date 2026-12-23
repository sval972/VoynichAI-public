import json
import unittest

from tools import E1310 as study


class VisibleVariantTests(unittest.TestCase):
    def test_visible_targets_preserve_donor_multiplicity_and_match_classes(self):
        frame = [dict(source_index=i, locus=f'f0r.{i}', page='f0r', group='f0', fold=0, line=text)
                 for i, text in enumerate(('HIDDEN aaa aaa oaa', 'PRIVATE ooo ooo', 'MASK ooo aaa'), 1)]
        layout = dict(NO_PREVIOUS_LABEL=1, WITH_PREVIOUS_LABEL=2, NO_DONOR_LENGTH=1, TARGET=1)
        expected = dict(lines=3, visible_targets=1, layout=layout)
        results = []
        for audit in (False, True):
            rows, excluded = study.train.train_tails(frame, audit)
            result, cases = study.prepare(rows, excluded, expected, lambda: None)
            entry, target, context, _, donors = cases[0]
            self.assertEqual((entry['word_index'], entry['donor_count'], context), (2, 3, 'o'))
            self.assertEqual(donors, [tuple('aaa'), tuple('aaa'), tuple('oaa')])
            self.assertEqual(result['support']['distinct_jobs'], 2)
            self.assertEqual(result['support']['donor_glyph_steps'], 6)
            self.assertFalse(result['support']['passes'])
            self.assertEqual(result['support']['observed_matches'],
                             {name: dict(targets=1, groups=1) for name in ('exact', 'variant')})
            prediction = study.variant.laws(target, donors, lambda _: (.05, .1), audit)
            self.assertEqual(prediction['observed'], [2, 1])
            results.append(result)
        study.base.near(results[1], json.loads(json.dumps(results[0])), 'owned round trip')

    def test_layout_mismatch_refused_before_evaluation(self):
        with self.assertRaises(AssertionError):
            study.prepare([], [], dict(layout={'TARGET': 1}, lines=0, visible_targets=1), lambda: None)


if __name__ == '__main__':
    unittest.main()
