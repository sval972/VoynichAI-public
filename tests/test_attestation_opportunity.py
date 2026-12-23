from fractions import Fraction
import unittest

from tools import E1257 as study


def fixture(count=24):
    forms = [['a', 'b'], ['b', 'a']]
    positive = dict(observed=True, expected='1/2', excess='1/2')
    negative = dict(observed=False, expected='1/2', excess='-1/2')
    hist = dict(status='VARIABLE', variant_hashes=['first', 'second'], off_fold_counts=[[1, 0]],
                occurrences=[dict(id=f'w{i}', fold=0, group=f'p{i}', word_hash='first', scored=positive)
                             for i in range(count)])
    native = dict(status='VARIABLE', variants=forms, off_fold_counts=[[1, 0]],
                  occurrences=[dict(source_index=i, position=1, locus=f'g{i}r.1', fold=0,
                                    group=f'g{i}', word=forms[1], scored=negative) for i in range(count)])
    history = dict(outcome='HISTORICAL_FORM_GAIN', scored=dict(dipl=dict(classes=[hist])),
                   support=dict(selections=dict(BOTH=count)))
    return {('E1256', None): history} | {('E1255', v): dict(classes=[native], support=dict(words=count))
                                         for v in study.base.VIEWS}


def rows(prefix, key, values):
    return [dict(group=f'{prefix}{i}', opportunity=list(key), observed=value) for i, value in enumerate(values)]


class TestAttestationOpportunity(unittest.TestCase):
    def test_same_fraction_does_not_match_different_class_sizes(self):
        hist = rows('h', (2, 1), [1]*24) + rows('i', (2, 2), [1]*5)
        native = rows('n', (4, 2), [0]*24) + rows('m', (2, 2), [1]*7)
        result, _, masses, _ = study.match(hist, native)
        self.assertEqual(masses, {})
        self.assertEqual([r['disposition'] for r in result['strata']], ['UNMATCHED', 'INACTIVE', 'UNMATCHED'])

    def test_matching_mass_and_exact_common_baseline(self):
        hist = rows('h', (2, 1), [1]*20+[0]*20) + rows('j', (3, 1), [1]*20)
        native = rows('n', (2, 1), [0]*20) + rows('m', (3, 1), [1]*5+[0]*5)
        prepared = study.match(hist, native)
        self.assertEqual(prepared[0]['support']['mass'], 30)
        a = study.summarize(prepared, 8, False)
        b = study.summarize(prepared, 8, True)
        self.assertEqual(Fraction(a['reference']['exact']), Fraction(4, 9))
        self.assertEqual(Fraction(a['delta']['exact']), Fraction(1, 2))
        study.base.near(a, b)

    def test_gate_blocks_both_scores(self):
        source = fixture(count=19)
        result = study.run(False, lambda s, v: source[s, v], lambda: None)
        self.assertEqual(result['outcome'], 'UNASSESSABLE_OPPORTUNITY_SUPPORT')
        self.assertEqual(result['summaries'], {})
        self.assertTrue(all('draws' not in r for r in result['comparisons'].values()))

    def test_saved_score_mismatch_refuses(self):
        source = fixture()
        record = source['E1255', 'ZL_EVA']['classes'][0]
        record['off_fold_counts'] = [[0, 1]]
        with self.assertRaises(AssertionError):
            study.run(True, lambda s, v: source[s, v], lambda: None)


if __name__ == '__main__':
    unittest.main()
