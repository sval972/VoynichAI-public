import unittest
from fractions import Fraction as F
from itertools import product,permutations
from src.statistics.joint_channel_key import JointChannelKey
from src.statistics.compiled_channel_key import CompiledChannelKey
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
def make(cls=CompiledChannelKey,streams=None,order=3,rate=F(3,100),uniform=False):
    start={a:F(1) if uniform else F(i+1) for i,a in enumerate('abc')};pair={p:F(1) if uniform else F(i+1,11) for i,p in enumerate(product('abc',repeat=2))};tri={p:F(1) if uniform else F(i+1,29) for i,p in enumerate(product('abc',repeat=3))} if order==3 else None
    return cls(BOOK,start,pair,rate,[['xxy']] if streams is None else streams,tri)
def clean(r):return {k:v for k,v in r.items() if k!='score_scope'}
def compare(a,b):
    return {**a,'records':[clean(r) for r in a['records']]}=={**b,'records':[clean(r) for r in b['records']]}
class Compiled(unittest.TestCase):
    def test_all_keys_order3(self):
        a=make();b=make(JointChannelKey)
        for k in permutations(range(3)):self.assertTrue(compare(a.evaluate(k),b.evaluate(k)))
    def test_all_keys_order2(self):
        a=make(order=2);b=make(JointChannelKey,order=2)
        for k in permutations(range(3)):self.assertTrue(compare(a.evaluate(k),b.evaluate(k)))
    def test_two_streams_reset(self):
        a=make(streams=[['x'],['y']]);b=make(JointChannelKey,streams=[['x'],['y']]);self.assertTrue(compare(a.evaluate([2,0,1]),b.evaluate([2,0,1])))
    def test_empty_identity(self):self.assertEqual(make(streams=[[]]).score([2,1,0],'total_mass'),1)
    def test_unknown_zero(self):self.assertEqual(make(streams=[['z']]).score([0,1,2],'total_mass'),0)
    def test_rate1_observed_zero(self):self.assertEqual(make(streams=[['x','y']],rate=1).score([0,1,2],'best_path_product'),0)
    def test_identity_target_mass(self):
        g=make();k=[0,1,2];e=g.evaluate(k);self.assertEqual(g.target_mass(g.compiled[0],e['records'][0]['selected_plaintext'],k,g.factors(k)),e['records'][0]['selected_stream_weight'])
    def test_nonidentity_inverse_target(self):
        g=make();k=[2,0,1];e=g.evaluate(k);self.assertEqual(g.target_mass(g.compiled[0],e['records'][0]['selected_plaintext'],k,g.factors(k)),e['records'][0]['selected_stream_weight'])
    def test_unknown_target(self):
        g=make();self.assertEqual(g.target_mass(g.compiled[0],'z',[0,1,2],g.factors([0,1,2])),0)
    def test_factor_first_pair_triple(self):
        g=make();self.assertEqual(g.features[('','aa')],((0,),(0,0)));self.assertEqual(g.features[('ab','c')],((0,1,2),))
    def test_binary_component_crosses_history(self):self.assertEqual(make().features[('a','ac')],((0,0),(0,0,2)))
    def test_mapped_lexical_ties(self):
        a=make(streams=[['xx']],uniform=True,rate=0);b=make(JointChannelKey,streams=[['xx']],uniform=True,rate=0)
        for k in permutations(range(3)):self.assertTrue(compare(a.evaluate(k),b.evaluate(k)))
    def test_variable_length_lexical(self):
        a=make(streams=[['xxx','y']]);b=make(JointChannelKey,streams=[['xxx','y']]);self.assertTrue(compare(a.evaluate([2,1,0]),b.evaluate([2,1,0])))
    def test_search_exact(self):
        a=make();b=make(JointChannelKey)
        for objective in ('total_mass','best_path_product'):
            for k in permutations(range(3)):self.assertEqual(a.search(k,objective),b.search(k,objective))
    def test_cache_false(self):
        g=make();g.evaluate([0,1,2],cache=False);self.assertEqual(g._cache,{})
    def test_cache_true(self):
        g=make();self.assertIs(g.evaluate([0,1,2]),g.evaluate([0,1,2]))
    def test_key_invalid(self):
        for k in ([0,0,2],[False,1,2],[1,2,3],None):
            with self.assertRaises(ValueError):make().evaluate(k)
    def test_empty_messages_invalid(self):
        with self.assertRaises(ValueError):make(streams=[])
    def test_flat_stream_invalid(self):
        with self.assertRaises(ValueError):make(streams=['x'])
    def test_bad_objective(self):
        with self.assertRaises(ValueError):make().score([0,1,2],'posterior')
    def test_bad_cap(self):
        with self.assertRaises(ValueError):make().search([0,1,2],'total_mass',True)
    def test_zero_search_ratio(self):
        r=make(streams=[['z']]).search([0,1,2],'total_mass');self.assertIsNone(r['trajectory'][0]['ratio']);self.assertTrue(r['converged'])
if __name__=='__main__':unittest.main()
