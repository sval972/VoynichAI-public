import unittest,math,json,itertools,copy
from fractions import Fraction as F
import numpy as np
from src.statistics.emission_main_effect import table,fit,TiltRows,sampler,decision
from src.statistics.eligible_line import FrozenRows
from src.statistics.continuous_line import ContinuousLine
from src.statistics.persistent_profiles import build_profiles,raw_score,mixtures
from src.statistics.productive_q_words import EOS,START
from tools.E1149_oracle import TiltOracle,verify_fit,engine

def fixture():
    lines=['ab ba a','b a bb','a b ab','bb a b'];rows=[dict(group=str(i),original_line=l) for i,l in enumerate(lines)];snap=ContinuousLine(lines,('a','b')).lm.snapshot();profiles=build_profiles(snap,rows,{str(i):'A' if i%2==0 else 'B' for i in range(4)})['models'];return snap,profiles

class EmissionTests(unittest.TestCase):
    def test_constant_bias_identity_all_rows(self):
        snap,_=fixture();bias=dict(bias_exact={u:'1' for u in (*snap['alphabet'],EOS)});law=TiltRows(snap,bias);base=FrozenRows(snap);self.assertEqual(law.first,base.first)
        for a,b in itertools.product((START,' ',*base.glyphs),base.glyphs):self.assertEqual(law.row((a,b)),base.row((a,b)))

    def test_positive_rows_and_context_invariant_odds(self):
        snap,_=fixture();bias=dict(bias_exact={u:str(i+1) for i,u in enumerate(snap['alphabet'])}|{EOS:'1'});law=TiltRows(snap,bias);base=FrozenRows(snap)
        for h in ((START,START),(START,'a'),('a','b'),('a',' ')):
            row=law.row(h);old=base.first if h==(START,START) else base.row(h);self.assertEqual(sum(row.values()),1);self.assertGreater(min(row.values()),0)
            for u,v in itertools.product(row,repeat=2):self.assertEqual(row[u]/row[v]/(old[u]/old[v]),F(bias['bias_exact'][u])/F(bias['bias_exact'][v]))

    def test_known_ipf_optimum_and_monotone_objective(self):
        B=np.array([[.7,.2,.1],[.1,.5,.4]]);true=np.array([2.,.5,1.]);P=B*true;P/=P.sum(axis=1)[:,None];t=dict(base=B,events=np.array([20.,30.])[:,None]*P,outcomes=['a','b',EOS],source_contexts=[],class_unit_counts={},class_events=50,global_events=50);x=fit(t)
        for u,v in zip(('a','b',EOS),true):self.assertAlmostEqual(float(F(x['bias_exact'][u])),v,places=6)
        self.assertLessEqual(x['max_margin_residual'],1e-8);self.assertTrue(all(a['objective']<=b['objective']+1e-8 for a,b in zip(x['trace'],x['trace'][1:])))

    def test_source_margins_original_rows_count_and_frozen_input(self):
        snap,profiles=fixture();before=json.dumps((snap,profiles),sort_keys=True);x=fit(table(snap,profiles['A']));self.assertLessEqual(verify_fit(snap,profiles['A'],x),1e-8);law=TiltRows(snap,x);o=TiltOracle(snap,x);s=sampler(law);a=engine(snap,x);rng=np.random.Generator(np.random.PCG64(1149))
        for k in (1,3,9):
            self.assertAlmostEqual(s.word_log(k),a.word_log(k),places=10)
            for _ in range(3):
                p=s.sample(rng,k);raw=raw_score(law,p['line'])['raw_log_probability'];self.assertAlmostEqual(raw,o.score(p['line']),places=10);self.assertAlmostEqual(raw-s.word_log(k),p['conditional_log_probability'],places=10);self.assertAlmostEqual(a.direct(p['line'],k),p['conditional_log_probability'],places=10)
        self.assertEqual(before,json.dumps((snap,profiles),sort_keys=True))

    def test_complete_mixture_and_opposed_decisions(self):
        from tools.E1142_profile_oracle import integrated
        xs=[{'A':-3.,'B':-4.},{'A':-2.,'B':-5.}];self.assertAlmostEqual(mixtures(xs,'2/3')['GROUP_STYLE'],integrated(xs,'2/3')['GROUP_STYLE'],places=12)
        pos=dict(mean=.01,low=.001,high=.02);neg=dict(mean=-.01,low=-.02,high=-.001);self.assertEqual(decision([pos,pos]),'CONTEXT_SPECIFIC_PROFILE_ADVANTAGE');self.assertEqual(decision([neg,neg]),'EMISSION_MAIN_EFFECT_ADVANTAGE');self.assertEqual(decision([pos,neg]),'UNRESOLVED_AT_REGISTERED_MARGIN');self.assertEqual(decision([dict(mean=.004,low=.001,high=.006,pooled=10)]*2),'UNRESOLVED_AT_REGISTERED_MARGIN')

    def test_closed_source_guards(self):
        from tools.E1149_io import allowed
        for p in ('literature/raw/E1148/search_tool_payload.json','results/E1148/complete.json','results/E1142/v1/metadata_frame.json','results/E007/v1/metadata_loci.jsonl.gz','results/E1146/physical/navigation.png','results/E1135/v1/x','data/raw/a','../results/E1122/a'):self.assertFalse(allowed(p),p)
