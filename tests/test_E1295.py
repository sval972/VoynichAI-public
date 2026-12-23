from math import log2
import unittest

from tools import E1295 as study


class SharedFlankTests(unittest.TestCase):
    def test_archive_reconstruction_and_exact_geometry(self):
        identity = dict(flanks=['a', 'c'], locus='b', group='g', length=3, word_index=1,
                        source_index=2, matched_size=1, pool_sizes=[2, 1],
                        donor_indices=dict(preceding=[1], following=[0]))
        preceding = dict(observed=[0, 1], expected=[0, 0],
                         scores=dict(base=0., exact=0., variant=log2(2), both=log2(2)))
        following = dict(observed=[0, 0], expected=[0, 0],
                         scores=dict(base=0., exact=0., variant=0., both=0.))
        gains = dict(preceding=1., following=0., preceding_minus_following=1.)
        payload = dict(outcome='UNRESOLVED', results={}, summaries={})
        for view in study.VIEWS:
            payload['results'][view] = dict(scored=[dict(identity, side=dict(preceding=preceding, following=following),
                                                       gains=gains)], eligible=[identity],
                                            triples=[['a', 'b', 'c']], support=dict(triples=1, groups=1, cases=1))
            payload['summaries'][view] = dict(preceding_minus_following=dict(mean=1.))
        rows, means = study.project(payload, lambda: None)
        self.assertEqual(rows['ZL_EVA'], [(('g', 'a', 'b', 'c', 3, 1), 1.)])
        self.assertEqual(means, dict(ZL_EVA=1., IT_EVA=1.))
        payload['results']['IT_EVA']['triples'] = [['a', 'b', 'other']]
        with self.assertRaises(AssertionError):
            study.project(payload, lambda: None)

    def test_equal_groups_and_minimum_cell_weights(self):
        a, b, c = [('g', 'a', 'b', 'c', 3, n) for n in (1, 2, 3)]
        rows = dict(ZL_EVA=[(a, .8)]*3+[(b, .2), (c, 1.)],
                    IT_EVA=[(a, .4), (b, .0)]*2)
        results = []
        for audit in (False, True):
            result, groups = study.prepare(rows, audit)
            self.assertEqual(result['support']['targets'], dict(ZL_EVA=4, IT_EVA=4))
            self.assertEqual([c['weight'] for c in result['matched']], [2, 1])
            self.assertFalse(result['support']['passes'])
            results.append(study.evaluate(result, groups, audit))
        study.base.near(*results, 'owned group resampling')
        self.assertAlmostEqual(results[0]['difference']['mean'], 1./3)

    def test_decision(self):
        self.assertEqual(study.decide({}), 'UNASSESSABLE_SHARED_FLANK_SUPPORT')
        for values, result in (((.03, .01, .05), 'ZL_RESIDUAL'),
                                ((-.03, -.05, -.01), 'IT_RESIDUAL'),
                                ((0, -.02, .02), 'WITHIN_WITNESS_MARGIN'),
                                ((.03, -.01, .05), 'UNRESOLVED')):
            self.assertEqual(study.decide(dict(difference=dict(zip(('mean', 'low', 'high'), values)))), result)


if __name__ == '__main__':
    unittest.main()
