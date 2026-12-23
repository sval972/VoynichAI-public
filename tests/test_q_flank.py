import unittest
from fractions import Fraction

from tools import E1244 as study


class QFlankTests(unittest.TestCase):
    def test_projection_holds_base_and_excludes_concordant_and_terminal(self):
        frame = [dict(source_index=i, locus=f'L{i}', page='f20', group='f20', fold=0, line=text)
                 for i, text in enumerate(('ay qok k', 'a ok ky', 'ay ok ky', 'a q ky'))]
        for audit in (False, True):
            result = study.prepare(frame, audit)
            self.assertEqual(result['strata'][0]['counts'],
                             dict(last_r=0, last_m=1, interior_r=1, interior_m=0))
            self.assertFalse(result['support']['passes'])
            self.assertEqual({r['status'] for r in result['ledger']},
                             {'DISCORDANT', 'CONCORDANT', 'TERMINAL', 'EMPTY_BASE'})

    def test_fixed_exact_probability_and_opposite_odds(self):
        strata = [dict(n=2, counts=dict(last_r=0,last_m=1,interior_r=1,interior_m=0))]*8
        result = study.score(strata, False)
        self.assertEqual(result, study.score(strata, True))
        self.assertEqual(Fraction(result['upper_tail']['exact']), Fraction(1,256))
        self.assertEqual(Fraction(result['preceding_or2']['exact']), Fraction(4,3)**8)
        self.assertEqual(Fraction(result['following_or2']['exact']), Fraction(2,3)**8)
        self.assertEqual(study.summarize({view: {'effect': dict(result)} for view in study.base.VIEWS}),
                         'PRECEDING_FLANK_SUPPORTED')
