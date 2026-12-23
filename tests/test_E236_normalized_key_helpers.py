import unittest
from fractions import Fraction as F
from itertools import product
from tools.E236_normalized_key_helpers import scale_weights
from tools.E233_unknown_key_full_cipher_helpers import solve
from src.statistics.compiled_channel_key import CompiledChannelKey

def weights():
    out={}
    for m in ('LA','EN'):
        w={p:F(2) for n in (1,2,3) for p in product('ab',repeat=n)};w[('a',)]=F(3) if m=='LA' else F(1);w[('b',)]=F(1) if m=='LA' else F(3);out[m]=w
    return out

class NormalizedKey(unittest.TestCase):
    def test_exact_common_scale(self):
        a=weights();b=scale_weights(a)
        for m,w in a.items():
            for p,v in w.items():self.assertEqual(b[m][p],v/23)
    def test_no_mutation(self):
        a=weights();old={m:dict(w) for m,w in a.items()};scale_weights(a);self.assertEqual(a,old)
    def test_identity(self):self.assertEqual(scale_weights(weights(),1),weights())
    def test_invalid_scale(self):
        for x in (True,0,-1,.5,None):
            with self.assertRaises(ValueError):scale_weights(weights(),x)
    def test_invalid_profiles_or_values(self):
        with self.assertRaises(ValueError):scale_weights({'LA':{('a',):F(1)}})
        for x in (True,0,-1,.5):
            a=weights();a['LA'][('a',)]=x
            with self.assertRaises(ValueError):scale_weights(a)
    def test_fixed_length_solver_trajectory_equivalence(self):
        request=dict(request_id='qualification',book={'x':['a'],'y':['b'],'z':['ab']},streams=[['x','y','z']]*4,rate='0');freq={'LA':[3,1],'EN':[1,3]};common=[[0,1],[1,0],[0,1]]
        old=solve(request,list('ab'),weights(),freq,common);new=solve(request,list('ab'),scale_weights(weights()),freq,common)
        self.assertEqual(old['selected_key'],new['selected_key']);self.assertEqual(old['winning_models'],new['winning_models']);self.assertEqual(new['selected_score'],old['selected_score']/F(23)**16)
        for m in ('LA','EN'):
            a=old['candidate_models'][m];b=new['candidate_models'][m];self.assertEqual(a['initial_keys'],b['initial_keys']);self.assertEqual(a['chosen_restart'],b['chosen_restart'])
            for t,u in zip(a['restarts'],b['restarts']):
                self.assertEqual(t['key'],u['key']);self.assertEqual(t['conditional_proposals'],u['conditional_proposals']);self.assertEqual(len(t['trajectory']),len(u['trajectory']))
                for p,q in zip(t['trajectory'],u['trajectory']):
                    for k in ('key','pair','previous_fixed_ratio','channel_factor','selected_plaintexts','reparse_gain'):self.assertEqual(p[k],q[k])
                    self.assertEqual(q['score'],p['score']/F(23)**16);self.assertEqual(q['context_score'],p['context_score']/F(23)**16)
    def test_variable_length_can_change_best_reading(self):
        w=weights()['LA'];w[('a',)]=F(2);w[('b',)]=F(1,2)
        def g(scale):return CompiledChannelKey({'x':['a'],'xx':['aa','b']},{p[0]:v*scale for p,v in w.items() if len(p)==1},{p:v*scale for p,v in w.items() if len(p)==2},F(3,100),[['xx']]*4,{p:v*scale for p,v in w.items() if len(p)==3})
        self.assertEqual(g(1).evaluate([0,1],cache=False)['records'][0]['selected_plaintext'],'aa');self.assertEqual(g(F(1,23)).evaluate([0,1],cache=False)['records'][0]['selected_plaintext'],'b')
    def test_fixed_key_path_support_invariant(self):
        w=weights()['LA'];book={'x':['a'],'xx':['aa','b']}
        def g(scale):return CompiledChannelKey(book,{p[0]:v*scale for p,v in w.items() if len(p)==1},{p:v*scale for p,v in w.items() if len(p)==2},F(3,100),[['xx']]*4,{p:v*scale for p,v in w.items() if len(p)==3})
        a=g(1).evaluate([0,1],cache=False);b=g(F(1,23)).evaluate([0,1],cache=False)
        for old,new in zip(a['records'],b['records']):self.assertEqual(old['paths'],new['paths'])

if __name__=='__main__':unittest.main()
