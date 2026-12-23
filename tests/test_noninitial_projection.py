import unittest,math,itertools
from fractions import Fraction as F
from src.statistics.noninitial_projection import project,kernel,score,decision
from src.statistics.word_budget_sampling import fixture_arrays,ConditionalWordSampler
from src.statistics.productive_q_words import EOS
from src.statistics.continuous_line import ContinuousLine
from src.statistics.eligible_line import FrozenRows
from tools.E1131_sampling_oracle import SamplingOracle
from tools.E1124_line_oracle import LineOracle
from tools.E1150_oracle import kernel as independent_kernel,score as independent_score

class IIDLaw:
    def row(self,h):return {'a':F(1,2),'b':F(1,2)} if h[-1]==' ' else {'a':F(3,10),'b':F(3,10),' ':F(3,10),EOS:F(1,10)}

class NoninitialTests(unittest.TestCase):
    def test_analytic_iid_normalized_tail_correct_arrival_and_count(self):
        engine=fixture_arrays();k=kernel(engine);self.assertAlmostEqual(sum(k['arrival_mass']),.75,places=12);self.assertAlmostEqual(k['first_word_end_probability'],.25,places=12);law=IIDLaw()
        for tail,K in (('a b',3),('ab a bb',4),('bb aba a a',5)):
            x=score(law,k,tail,K);self.assertAlmostEqual(x['conditional_tail_log_probability'],engine.log_probability(tail,K-1),places=12)
        words=[''.join(xs) for n in (1,2,3) for xs in itertools.product('ab',repeat=n)];total=sum(math.exp(score(law,k,a+' '+b,3)['conditional_tail_log_probability']) for a,b in itertools.product(words,repeat=2));self.assertAlmostEqual(total,(1-.6**3)**2,places=12);self.assertGreater(total/.75,total)

    def test_forward_dense_and_count_mass_identity(self):
        snap=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b')).lm.snapshot();e=ConditionalWordSampler(snap);a=SamplingOracle(snap);p=kernel(e);q=independent_kernel(a)
        for x,y in zip(p['arrival_mass'],q['arrival_mass']):self.assertAlmostEqual(x,y,places=11)
        for K in (3,8,64):self.assertAlmostEqual(p['word_count_log_probabilities'][K],q['word_count_log_probabilities'][K],places=10)
        law=FrozenRows(snap);o=LineOracle(snap);tail='a bb';x=score(law,p,tail,3);y=independent_score(o,q,tail,3);self.assertAlmostEqual(x['conditional_tail_log_probability'],y['conditional_tail_log_probability'],places=10)

    def test_marginal_contains_every_observed_firstword_path(self):
        e=fixture_arrays();k=kernel(e);law=IIDLaw();tail='ab a';m=score(law,k,tail,3)['conditional_tail_log_probability'];partial=0.
        for n in range(1,7):
            for xs in itertools.product('ab',repeat=n):
                p=e.log_probability(''.join(xs)+' '+tail,3);self.assertGreaterEqual(m+1e-12,p);partial+=math.exp(p)
        self.assertAlmostEqual(partial,math.exp(m)*(1-.6**6),places=12)

    def test_firstword_value_absent_and_input_traps(self):
        self.assertEqual(project('aaa a b'),project('b a b'));self.assertEqual(set(project('aaa a b')),{'tail','K','observed_glyphs'})
        e=fixture_arrays();k=kernel(e)
        for tail,K in (('a b',2),('a b',4),(' a b',3),('a  b',4)):
            with self.assertRaises(ValueError):score(IIDLaw(),k,tail,K)

    def test_mixture_accounting_and_opposed_decisions(self):
        from src.statistics.persistent_profiles import mixtures
        from tools.E1142_profile_oracle import integrated
        rows=[{'A':-4.,'B':-5.},{'A':-3.,'B':-6.}];self.assertAlmostEqual(mixtures(rows,'2/3')['GROUP_STYLE'],integrated(rows,'2/3')['GROUP_STYLE'],places=12);pos=dict(mean=.01,low=.001,high=.02);neg=dict(mean=-.01,low=-.02,high=-.001);self.assertEqual(decision([pos,pos]),'CONTEXT_ADVANTAGE_IN_NONINITIAL_RECORDS');self.assertEqual(decision([neg,neg]),'EMISSION_ADVANTAGE_IN_NONINITIAL_RECORDS');self.assertEqual(decision([pos,neg]),'UNRESOLVED_IN_NONINITIAL_RECORDS')

    def test_closed_protected_and_source_grammar_paths(self):
        from tools.E1150_io import allowed
        for p in ('results/E1111/v1/ZL_EVA/occurrences.jsonl.gz','results/E1135/v1/a','results/E1142/v1/metadata_frame.json','results/E1148/complete.json','literature/raw/E1148/search_tool_payload.json','data/raw/a','../results/E1122/a'):self.assertFalse(allowed(p),p)
