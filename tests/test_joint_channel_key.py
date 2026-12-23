import unittest
from fractions import Fraction as F
from itertools import product,permutations
from src.statistics.joint_channel_key import JointChannelKey

BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
def make(streams=None,rate=F(3,100),uniform=False,trigram=True):
    start={a:F(1) if uniform else F(i+1) for i,a in enumerate('abc')};pair={p:F(1) if uniform else F(i+1,11) for i,p in enumerate(product('abc',repeat=2))}
    triple={p:F(1) if uniform else F(i+1,29) for i,p in enumerate(product('abc',repeat=3))} if trigram else None
    return JointChannelKey(BOOK,start,pair,rate,[['xxy']] if streams is None else streams,triple)
class Joint(unittest.TestCase):
    def test_identity_record(self):self.assertEqual(make().evaluate([0,1,2])['records'][0]['tokens'],['xxy'])
    def test_all_shape_invariant(self):
        g=make();self.assertEqual(len({g.evaluate(k)['joint_paths'] for k in permutations(range(3))}),1)
    def test_uniform_scores_invariant(self):
        g=make(uniform=True);self.assertEqual(len({g.score(k,'total_mass') for k in permutations(range(3))}),1)
    def test_empty_identity_mass(self):self.assertEqual(make([[]]).score([0,1,2],'total_mass'),1)
    def test_empty_identity_best(self):self.assertEqual(make([[]]).score([0,1,2],'best_path_product'),1)
    def test_unknown_zero(self):self.assertEqual(make([['z']]).score([0,1,2],'total_mass'),0)
    def test_zero_search_retained(self):
        r=make([['z']]).search([0,1,2],'total_mass');self.assertEqual(r['score'],0);self.assertTrue(r['converged']);self.assertIsNone(r['trajectory'][0]['ratio'])
    def test_observed_barrier_impossible(self):self.assertEqual(make([['x','y']],rate=1).score([0,1,2],'best_path_product'),0)
    def test_stream_reset_product(self):
        k=[2,0,1];a=make([['x']]);b=make([['y']]);both=make([['x'],['y']]);self.assertEqual(both.score(k,'total_mass'),a.score(k,'total_mass')*b.score(k,'total_mass'))
    def test_path_mass_greater_equal_best(self):
        for k in permutations(range(3)):
            g=make();self.assertGreaterEqual(g.score(k,'total_mass'),g.score(k,'best_path_product'))
    def test_tie_keeps_start(self):
        self.assertEqual(make(uniform=True).search([2,0,1],'total_mass')['key'],[2,0,1])
    def test_strict_trajectory(self):
        r=make().search([2,1,0],'best_path_product');self.assertTrue(all(b['score']>a['score'] for a,b in zip(r['trajectory'],r['trajectory'][1:])))
    def test_all_endpoint_neighbors(self):
        g=make();r=g.search([2,1,0],'total_mass')
        for a,b in ((0,1),(0,2),(1,2)):
            k=list(r['key']);k[a],k[b]=k[b],k[a];self.assertLessEqual(g.score(k,'total_mass'),r['score'])
    def test_order2_supported(self):self.assertGreater(make(trigram=False).score([0,1,2],'total_mass'),0)
    def test_cache_idempotent(self):
        g=make();self.assertIs(g.evaluate([0,1,2]),g.evaluate((0,1,2)));self.assertEqual(len(g._cache),1)
    def test_duplicate_key_rejected(self):
        with self.assertRaises(ValueError):make().evaluate([0,0,2])
    def test_bool_key_rejected(self):
        with self.assertRaises(ValueError):make().evaluate([False,1,2])
    def test_key_range_rejected(self):
        with self.assertRaises(ValueError):make().evaluate([1,2,3])
    def test_no_message_rejected(self):
        with self.assertRaises(ValueError):make([])
    def test_flat_stream_rejected(self):
        with self.assertRaises(ValueError):make(['x'])
    def test_objective_rejected(self):
        with self.assertRaises(ValueError):make().score([0,1,2],'plaintext_posterior')
    def test_cap_rejected(self):
        for cap in (-1,True,.1):
            with self.assertRaises(ValueError):make().search([0,1,2],'total_mass',cap)
    def test_zero_cap_keeps_key(self):self.assertEqual(make().search([0,1,2],'total_mass',0)['key'],[0,1,2])
if __name__=='__main__':unittest.main()
