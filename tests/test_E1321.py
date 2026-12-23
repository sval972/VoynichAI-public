import math
import unittest
from itertools import product

from src.statistics.continuous_line import ContinuousLine
from src.statistics.noninitial_projection import kernel, score
from src.statistics.productive_q_words import EOS
from tools import E1321 as study


class ConditionalContextTests(unittest.TestCase):
    def test_tilt_length_mass_matches_full_small_spelling_sum(self):
        snapshot = ContinuousLine(['a ab aa', 'a b bb', 'ab b ba'], tuple('ab')).lm.snapshot()
        bias = {u:('2' if u == 'a' else '1') for u in (*snapshot['alphabet'], EOS)}
        fit = {'bias_exact':bias}
        law = study.TiltRows(snapshot, fit)
        k = kernel(study.sampler(law))
        tails = [a+' '+''.join(b) for a in 'ab' for b in product('ab', repeat=2)]
        expected = math.log(sum(math.exp(score(law, k, s, 3)['conditional_tail_log_probability']) for s in tails))
        for audit in (False, True):
            e, p = study.emission_engine(snapshot, fit, k, audit)
            estimate = study.backward if audit else study.forward
            observed = estimate(e, p, [1,2], 3)['conditional_shape_log_probability']
            self.assertAlmostEqual(observed, expected, places=11)

    def test_group_conditional_is_normalized_under_both_models(self):
        normals = dict.fromkeys(study.MODELS, 0.)
        for a,b in product((0,1), repeat=2):
            rows = []
            for target in (a,b):
                shape = dict(A=math.log(.6), B=math.log(.8))
                full = dict(A=math.log([.3,.3][target]), B=math.log([.2,.6][target]))
                simple = dict(A=math.log([.1,.5][target]), B=math.log([.4,.4][target]))
                rows.append(dict(spelling=dict(zip(study.MODELS, (full,simple))),
                                 lengths=dict.fromkeys(study.MODELS, shape)))
            a_result, a_gain = study.group_gain(rows,'2/5',False)
            b_result, b_gain = study.group_gain(rows,'2/5',True)
            study.io.near(a_result, b_result)
            study.io.near(a_gain, b_gain)
            for m in study.MODELS:
                normals[m] += math.exp(a_result[m]['conditional'])
        for total in normals.values():
            self.assertAlmostEqual(total,1.)

    def test_two_view_margin_and_paired_group_round_trip(self):
        rows = [dict(group='f1',glyphs=10,gains_bits=dict(spelling=.3,lengths=.1,conditional=.2)),
                dict(group='f2',glyphs=12,gains_bits=dict(spelling=.24,lengths=.12,conditional=.12))]
        a,b = [study.summarize(rows, 7, audit) for audit in (False,True)]
        study.io.near(a,b)
        self.assertEqual(study.decide({'ZL':a['summary'],'IT':b['summary']}), 'CONTEXT_ADVANTAGE_AT_EXACT_LENGTHS')


if __name__ == '__main__':
    unittest.main()
