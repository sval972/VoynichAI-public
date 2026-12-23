import unittest
from fractions import Fraction as F
from itertools import product,permutations
from src.statistics.compiled_channel_key import CompiledChannelKey
from src.statistics.alternating_channel_key import search,latent_state
BOOK={'x':['a','b'],'y':['c'],'xx':['aa','b'],'xy':['ac']}
def make(streams=None,order=3,rate=F(3,100),uniform=False):
    start={a:F(1) if uniform else F(i+1) for i,a in enumerate('abc')};pair={p:F(1) if uniform else F(i+1,11) for i,p in enumerate(product('abc',repeat=2))};tri={p:F(1) if uniform else F(i+1,29) for i,p in enumerate(product('abc',repeat=3))} if order==3 else None
    return CompiledChannelKey(BOOK,start,pair,rate,[['xxy']] if streams is None else streams,tri)
class Alternating(unittest.TestCase):
    def test_initial_inverse_latents(self):
        g=make();k=[2,0,1];r=latent_state(g,k,g.evaluate(k));self.assertEqual([''.join(g.alphabet[k[i]] for i in s) for s in r['base_streams']],r['selected_plaintexts'])
    def test_channel_factor_exact(self):
        g=make();r=latent_state(g,[0,1,2],g.evaluate([0,1,2]));self.assertEqual(r['context_score']*r['channel_factor'],r['score'])
    def test_fullscores_exact(self):
        g=make()
        for k in permutations(range(3)):
            r=search(g,k)
            for t in r['trajectory']:self.assertEqual(t['score'],g.evaluate(t['key'])['best_path_product'])
    def test_strict_monotone(self):
        g=make()
        for k in permutations(range(3)):
            ts=search(g,k)['trajectory'];self.assertTrue(all(b['score']>a['score'] for a,b in zip(ts,ts[1:])))
    def test_envelope_exact(self):
        g=make()
        for k in permutations(range(3)):
            for t in search(g,k)['trajectory'][1:]:self.assertGreaterEqual(t['reparse_gain'],1);self.assertEqual(t['score'],t['reparse_gain']*t['previous_frozen_candidate_score'])
    def test_no_key_revisit(self):
        ts=search(make(),[2,1,0])['trajectory'];self.assertEqual(len(ts),len({tuple(t['key']) for t in ts}))
    def test_conditional_stop(self):self.assertTrue(search(make(),[0,1,2])['conditional_converged'])
    def test_zero_unreadable(self):
        r=search(make([['z']]),[0,1,2]);self.assertTrue(r['zero_unreadable']);self.assertIsNone(r['conditional_converged']);self.assertEqual(r['stop_reason'],'unreadable')
    def test_zero_latent_none(self):
        g=make([['z']]);r=latent_state(g,[0,1,2],g.evaluate([0,1,2]));self.assertIsNone(r['base_streams']);self.assertIsNone(r['channel_factor'])
    def test_rate1_barrier_unreadable(self):self.assertTrue(search(make([['x','y']],rate=1),[0,1,2])['zero_unreadable'])
    def test_empty_identity(self):
        r=search(make([[]]),[2,1,0]);self.assertEqual(r['score'],1);self.assertTrue(r['conditional_converged'])
    def test_uniform_tie_keeps_initial(self):self.assertEqual(search(make(uniform=True),[2,0,1])['key'],[2,0,1])
    def test_order2(self):self.assertTrue(search(make(order=2),[2,1,0])['conditional_converged'])
    def test_separate_streams(self):
        r=search(make([['x'],['y']]),[2,1,0]);self.assertEqual(len(r['trajectory'][0]['base_streams']),2)
    def test_cap_zero_keeps_initial(self):self.assertEqual(search(make(),[2,1,0],0)['key'],[2,1,0])
    def test_invalid_cap(self):
        for cap in (-1,True,.1):
            with self.assertRaises(ValueError):search(make(),[0,1,2],cap)
    def test_invalid_initial(self):
        with self.assertRaises(ValueError):search(make(),[0,0,2])
    def test_proposals_multiples(self):self.assertEqual(search(make(),[2,1,0])['conditional_proposals']%3,0)
    def test_no_claim_full_neighborhood(self):self.assertNotIn('globally_optimal',search(make(),[2,1,0]))
    def test_initial_best_lex_reading(self):
        g=make();r=search(g,[0,1,2]);self.assertEqual(r['trajectory'][0]['selected_plaintexts'],[z['best_plaintext_minimum'] for z in g.evaluate([0,1,2])['records']])
if __name__=='__main__':unittest.main()
