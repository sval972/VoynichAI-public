import itertools
import math
import unittest

from tools import E1182 as study


class ShelfStoppingTests(unittest.TestCase):
    def test_longest_match_and_full_line_exclusions(self):
        for audit in (False, True):
            self.assertEqual(study.segment('cfhshckhq', audit), ['cfh', 'sh', 'ckh', 'q'])
            self.assertIsNone(study.segment('chyx', audit))
            base = dict(source_index=0, locus='a', page='p', group='g', fold=0)
            rows = [dict(base, line='aq qch sh'), dict(base, source_index=1, group='f2', line='aq qch sh'),
                    dict(base, source_index=2, line='aq qch shx')]
            lines, exclusions = study.project(rows, audit)
            self.assertEqual(len(lines), 1)
            self.assertEqual([item['reason'] for item in exclusions],
                             ['EXTERNAL_A2_FIT_GROUP', 'UNSUPPORTED_UNIT_IN_LINE'])

    def test_compartment_replay_and_firstword_condition(self):
        words = [['a', 'q'], ['q', 'ch'], ['sh']]
        target = [(('q', study.SPACE, 'q'), 1, False), ((study.SPACE, 'q', 'ch'), 2, True),
                  (('ch', study.SPACE, 'sh'), 1, True)]
        for audit in (False, True):
            self.assertEqual(list(study.events(words, audit)), target)
            self.assertEqual(list(study.events([['q'], *words[1:]], audit)), target)

    def test_isotonic_binomial_optimum_and_independent_oracle(self):
        self.assertEqual(study.monotone_rates([9, 2, 8], [10, 10, 10]), [.55, .55, .8])
        for stops in itertools.product(range(3), repeat=4):
            bins = list(zip(stops, [2, 3, 4, 5])) + [(0, 0)] * 4
            constant, mono, free = study.cell_laws(bins)
            c_ref, m_ref, f_ref = study.cell_laws(bins, True)
            self.assertAlmostEqual(constant, c_ref, places=14)
            self.assertEqual(mono, sorted(mono))
            for a, b in zip(mono + free, m_ref + f_ref):
                self.assertAlmostEqual(a, b, places=14)
                self.assertTrue(0 < a < 1)

    def test_glyph_emissions_are_shared_and_stopping_is_proper(self):
        lines = [dict(events=list(study.events([['q'], ['q', 'q', 'q'], ['q']])))]
        model = study.fit(lines)
        context = ('q', 'q')
        for age in (1, 3, 64, 65):
            joint = [study.event_probabilities(model, (*context, glyph), age) for glyph in study.UNITS]
            for law in range(3):
                self.assertAlmostEqual(math.fsum(p * h[law] + p * (1 - h[law]) for p, h in joint), 1.)
                if age == 65:
                    self.assertTrue(all(h[law] == 1 for _, h in joint))
        for law in range(3):
            mass = []
            survival = 1.
            for age in range(1, 66):
                _, hazards = study.event_probabilities(model, ('q', 'q', 'q'), age)
                mass.append(survival * hazards[law])
                survival *= 1 - hazards[law]
            self.assertAlmostEqual(math.fsum(mass), 1.)
            self.assertEqual(survival, 0.)

    def test_cross_fold_fit_excludes_query_and_frozen_conjunction(self):
        rows = [dict(source_index=i, locus=str(i), page='p', group='g' + str(i), fold=i, line='aq qq qqq')
                for i in range(5)]
        data = study.prepare(rows, False, lambda: None)
        self.assertEqual(data[3][0], ['g1', 'g2', 'g3', 'g4'])
        self.assertFalse(data[-1]['ready'])
        both = {key: dict(mean=.006, low=.001) for key in study.CONTRASTS}
        boundary = {key: dict(mean=.005, low=.001) for key in study.CONTRASTS}
        self.assertTrue(all(study.decision({'ZL': both, 'IT': both}).values()))
        self.assertFalse(any(study.decision({'ZL': both, 'IT': boundary}).values()))


if __name__ == '__main__':
    unittest.main()
