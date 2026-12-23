import unittest,math,itertools
from fractions import Fraction as F
from src.statistics import boundary_preserving_edits as p
from tools import boundary_edit_oracle as a

class BoundaryEditTests(unittest.TestCase):
    def test_new_scope_source_barriers_and_decision(self):
        from tools.E1159_io import allowed,SOURCES
        self.assertTrue(all(allowed(s) for s in SOURCES))
        for s in ('data/raw/a','results/E1111/v1/ZL_EVA/occurrences.jsonl.gz','results/E1134/v1/IT_STA/frame.json.gz','results/E1134/v1/../frame.json.gz'):self.assertFalse(allowed(s))
        x=dict(summary={c:dict(mean=.02,low=.001) for c in p.CONTRASTS});self.assertEqual(p.decision([x,x]),'FINITE_EDIT_PREDICTIVE_ADVANTAGE');x['summary']['EDIT_over_COPY']['mean']=0;self.assertEqual(p.decision([x,x]),'EXACT_MEMORY_ADVANTAGE_ONLY');x['summary']['COPY_over_FULL']['low']=0;self.assertEqual(p.decision([x,x]),'EDIT_CRITERION_NOT_MET')
    def test_finite_path_normalization_and_empty_deletion(self):
        for w in ('a','ab','aaa'):
            ps=list(a.paths(w,'ab'));self.assertEqual(sum(v for _,v in ps),1);self.assertEqual(sum(v for s,v in ps if not s),F(1,4) if len(w)==1 else 0)
    def test_inverse_scoring_forward_paths_duplicate_positions(self):
        x=p.EditMemory('ab');y=a.EditMemory('ab')
        for w in ('a','aaa','ab','a','b'):
            x.observe(w);y.observe(w)
            for n in range(1,5):
                for letters in itertools.product('ab',repeat=n):
                    target=''.join(letters);s=x.score(target);t=y.score(target)
                    for k in s:
                        if math.isinf(s[k]):self.assertEqual(s[k],t[k])
                        else:self.assertAlmostEqual(s[k],t[k],places=12)
    def test_first_marginal_preserved_with_analytic_generator_tail(self):
        memory=p.EditMemory('ab')
        for w in ('a','ab','aaa'):memory.observe(w)
        first={'a':F(1,3),'b':F(2,3)}
        # GEN: first drawn above, length geometric(.5), uniform subsequent units.
        for u in 'ab':
            es=math.fsum(math.exp(memory.score(u+''.join(t))['conditional_remainder_log_probability']) for n in range(4) for t in itertools.product('ab',repeat=n))
            self.assertAlmostEqual(es,1,places=12)
            gen_finite=sum(F(1,2)**(n+1) for n in range(4));gen_tail=F(1,16)
            for w in (F(0),F(2,5),F(1)):
                mass=float((1-w)*first[u]*(gen_finite+gen_tail))+float(w*first[u])*es;self.assertAlmostEqual(mass,float(first[u]),places=12)
    def test_score_before_observe_and_empty_fallback(self):
        m=p.EditMemory('ab');self.assertIsNone(m.score('a'));m.observe('b');s=m.score('a');self.assertEqual(s['prior_words'],1);self.assertEqual(s['exact_copy_prior_count'],0);self.assertEqual(m.n,1)
    def test_exact_copy_first_matching_and_fallback(self):
        x=p.EditMemory('abc');y=a.EditMemory('abc')
        for w in ('ab','a','ab','ba'):x.observe(w);y.observe(w)
        for u in 'ab':
            self.assertAlmostEqual(sum(math.exp(x.copy_log(w)) for w in set(y.occurrences) if w[0]==u),1,places=12)
        for w in ('ab','a','ba','aa','c'):
            s=x.copy_log(w);t=y.copy_log(w)
            if s is None or math.isinf(s):self.assertEqual(s,t)
            else:self.assertAlmostEqual(s,t,places=12)
        self.assertIsNone(x.copy_log('c'))
    def test_beta_integral_exact_assignments_including_zeros(self):
        rs=[F(0),F(1,3),F(5),F(1)]
        x=p.IntegratedRate();y=a.IntegratedRate()
        for r in rs:x.add(math.log(float(r)) if r else -math.inf);y.add(math.log(float(r)) if r else -math.inf)
        n=len(rs);exact=F(0)
        for bits in itertools.product((0,1),repeat=n):
            k=sum(bits);exact+=math.prod(r for r,b in zip(rs,bits) if b)*F(math.factorial(k)*math.factorial(n-k),math.factorial(n+1))
        self.assertAlmostEqual(x.log_integral(),math.log(float(exact)),places=12);self.assertAlmostEqual(y.log_integral(),math.log(float(exact)),places=12)
    def test_rate_all_equal_and_none_support(self):
        for n in (0,1,50):
            x=p.IntegratedRate();y=p.IntegratedRate()
            for _ in range(n):x.add(0.);y.add(-math.inf)
            self.assertAlmostEqual(x.log_integral(),0,places=12);self.assertAlmostEqual(y.log_integral(),-math.log(n+1),places=12)
    def test_conditional_first_and_word_telescoping(self):
        from src.statistics.word_budget_sampling import fixture_arrays
        from src.statistics.wholeword_cache import WordKernel
        kernel=WordKernel.__new__(WordKernel);kernel.engine=fixture_arrays(2);kernel.ids={'a':0,'b':1};kernel.cache={}
        for m in (1,3):
            for prev in (None,'a','b'):
                self.assertAlmostEqual(sum(math.exp(p.first_log(kernel,u,m,prev)) for u in 'ab'),1,places=12)
                for u in 'ab':
                    total=0.
                    for n in range(1,13):
                        for t in itertools.product('ab',repeat=n-1):total+=math.exp(kernel.word_log(u+''.join(t),m,prev))
                    # IID fixture's unbounded continuation tail is .6^12.
                    self.assertAlmostEqual(total,math.exp(p.first_log(kernel,u,m,prev))*(1-.6**12),places=11)
