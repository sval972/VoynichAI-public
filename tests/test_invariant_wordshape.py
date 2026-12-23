import unittest,itertools,math
from types import SimpleNamespace
import numpy as np
from src.statistics.invariant_wordshape import project,forward
from tools.E1155_oracle import backward
from src.statistics.word_budget_sampling import fixture_arrays,ConditionalWordSampler
from src.statistics.noninitial_projection import kernel,score
from src.statistics.continuous_line import ContinuousLine
from src.statistics.eligible_line import FrozenRows
from src.statistics.persistent_profiles import mixtures
from src.statistics.emission_main_effect import sampler
from src.statistics.productive_q_words import START,EOS

def oracle_arrays(e):return SimpleNamespace(gs=e.gs,n=e.g,glyph=e.glyph,space=e.space,end=e.end,post=e.jump)

class IID:
    first={'a':.5,'b':.5}
    def row(self,h):return self.first if h[-1]==' ' else {'a':.3,'b':.3,' ':.3,EOS:.1}

class ShapeTests(unittest.TestCase):
    def test_iid_closed_form_and_truncated_normalization(self):
        e=fixture_arrays();k=kernel(e)
        for lengths in ([1,1],[2,3],[3,1,2]):
            x=forward(e,k,lengths,len(lengths)+1);expected=sum(math.log(.4)+(n-1)*math.log(.6) for n in lengths);self.assertAlmostEqual(x['conditional_shape_log_probability'],expected,places=12);self.assertAlmostEqual(backward(oracle_arrays(e),k,lengths,len(lengths)+1)['conditional_shape_log_probability'],expected,places=12)
        total=sum(math.exp(forward(e,k,list(ls),3)['conditional_shape_log_probability']) for ls in itertools.product(range(1,11),repeat=2));self.assertAlmostEqual(total,(1-.6**10)**2,places=12);self.assertGreater(total/sum(k['arrival_mass']),1.)
    def test_exhaustive_literal_spellings(self):
        e=fixture_arrays();k=kernel(e)
        for ls in ([1,1],[2,2],[2,1,2]):
            words=[[''.join(x) for x in itertools.product('ab',repeat=L)] for L in ls];total=sum(math.exp(score(IID(),k,' '.join(ws),len(ls)+1)['conditional_tail_log_probability']) for ws in itertools.product(*words));self.assertAlmostEqual(math.log(total),forward(e,k,ls,len(ls)+1)['conditional_shape_log_probability'],places=12)
    def test_every_small_glyph_permutation_and_asymmetric_backward(self):
        gs=tuple('abc');snapshot=ContinuousLine(['a ab cc','ab a b','cc a abc','a b c'],gs).lm.snapshot();base=FrozenRows(snapshot);e=ConditionalWordSampler(snapshot);k=kernel(e);expected=forward(e,k,[2,3],3)['conditional_shape_log_probability']
        for p in itertools.permutations(gs):
            d=dict(zip(gs,p));d.update({' ':' ',START:START,EOS:EOS})
            def row(h):
                raw=base.row(tuple(d[u] for u in h));return {u:raw[d[u]] for u in (*gs,' ',EOS) if d[u] in raw}
            law=SimpleNamespace(glyphs=gs,first={u:base.first[d[u]] for u in gs},row=row);other=sampler(law);ko=kernel(other);a=forward(other,ko,[2,3],3);b=backward(oracle_arrays(other),ko,[2,3],3);self.assertAlmostEqual(a['conditional_shape_log_probability'],expected,places=11);self.assertAlmostEqual(a['conditional_shape_log_probability'],b['conditional_shape_log_probability'],places=11)
    def test_underflow_safe_arrival_and_original_K(self):
        e=fixture_arrays();k=kernel(e);ls=[1000,1000];x=forward(e,k,ls,3);y=backward(oracle_arrays(e),k,ls,3);self.assertTrue(math.isfinite(x['conditional_shape_log_probability']));self.assertAlmostEqual(x['conditional_shape_log_probability'],2*math.log(.4)+1998*math.log(.6),places=10);self.assertAlmostEqual(x['conditional_shape_log_probability'],y['conditional_shape_log_probability'],places=10)
        bad=dict(k,word_count_log_probabilities=k['word_count_log_probabilities'][:]);bad['word_count_log_probabilities'][3]=k['word_count_log_probabilities'][2];self.assertGreater(abs(forward(e,bad,[1,1],3)['conditional_shape_log_probability']-forward(e,k,[1,1],3)['conditional_shape_log_probability']),.1)
    def test_length_only_projection_and_invalid_targets(self):
        self.assertEqual(project('aa b',3),project('zz q',3));self.assertEqual(set(project('aa b',3)),{'lengths','K','observed_words'});e=fixture_arrays();k=kernel(e)
        for ls,K in [([1,1],2),([1],3),([0,1],3),([True,1],3),([4096,1],3)]:
            with self.assertRaises(ValueError):forward(e,k,ls,K)
    def test_matched_marginals_singleton_and_identical_components(self):
        one=[dict(A=-2.,B=-4.)];x=mixtures(one,'2/5');self.assertEqual(x['GROUP_STYLE'],x['IID_STYLE']);same=[dict(A=-2.,B=-2.),dict(A=-5.,B=-5.)];x=mixtures(same,'2/5');self.assertAlmostEqual(x['GROUP_STYLE'],x['IID_STYLE'],places=12);self.assertGreater(mixtures([dict(A=-1.,B=-5.)]*2,'2/5')['GROUP_STYLE'],mixtures([dict(A=-1.,B=-5.)]*2,'2/5')['IID_STYLE'])
    def test_opposed_decisions_and_frozen_margin(self):
        from tools.E1155_work import decision
        pos=dict(mean=.02,low=.001,high=.03);neg=dict(mean=-.02,low=-.03,high=-.001);small=dict(mean=.005,low=.001,high=.009);self.assertEqual(decision([pos,pos]),'PERSISTENT_RENAMING_INVARIANT_SHAPE_INFORMATION');self.assertEqual(decision([neg,neg]),'IID_SHAPE_ADVANTAGE');self.assertEqual(decision([pos,neg]),'UNRESOLVED_INVARIANT_SHAPE');self.assertEqual(decision([small,small]),'UNRESOLVED_INVARIANT_SHAPE')
    def test_projection_has_no_glyphs_and_rejects_protected_fit_leakage(self):
        from unittest.mock import patch
        from tools.E1155_io import minimal,independent_minimal
        r=dict(source_index=1,locus='f1r.1',page='f1r',group='f1',fold=0,tail='aa b',K=3,observed_glyphs=3);split={'f1':dict(split='train',pages=['f1r'])};fits={'ZL_EVA':{'0':['f2']}}
        with patch('tools.E1155_io.query',return_value=r):
            x=minimal('fixture',{'fixture':'hash'},split,fits,'ZL_EVA',0);self.assertNotIn('tail',x);self.assertNotIn('observed_glyphs',x);self.assertEqual(x,independent_minimal('fixture',{'fixture':'hash'},split,fits,'ZL_EVA',0));self.assertFalse(x['actual_glyphs_or_firstword_supplied']);split['f1']['split']='validation'
            with self.assertRaises(AssertionError):minimal('fixture',{'fixture':'hash'},split,fits,'ZL_EVA',0)
            split['f1']['split']='train';fits['ZL_EVA']['0']=['f1']
            with self.assertRaises(AssertionError):minimal('fixture',{'fixture':'hash'},split,fits,'ZL_EVA',0)
