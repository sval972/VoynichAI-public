import unittest,itertools,math,copy
import numpy as np
from src.statistics.wholeword_cache import WordKernel,AllLengthCache,bootstrap,decision
from src.statistics.word_budget_sampling import fixture_arrays
from src.statistics.continuous_line import ContinuousLine
class WholewordCacheTests(unittest.TestCase):
    def test_independent_rational_word_kernel(self):
        from tools.E1133_word_oracle import WordOracle
        law=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b'));w=WordKernel(law.lm.snapshot());o=WordOracle(law.lm.snapshot())
        for m,prev,word in itertools.product((1,2,10),(None,'a','b'),('a','b','aba','bbb')):self.assertAlmostEqual(w.word_log(word,m,prev),o.word_log(word,m,prev),places=10)
    def test_group_source_count_fold_identity_guard(self):
        from tools.E1133_inputs import validate_group
        r=dict(source_index=1,locus='f1r.1',page='f1r',group='f1',fold=0,n_gaps=5,stream=list('abcdef'),cuts=[2,4]);s={k:r[k] for k in ('source_index','locus','page','group','fold','n_gaps')};s.update(k=3,l=6);old=dict(group='f1',fold=0,lines=1,glyphs=6,source_rows=[s]);self.assertEqual(validate_group(old,[r]),[r])
        for k,v in [('fold',1),('group','f2'),('k',4),('page','f1v')]:
            bad=copy.deepcopy(old);bad['source_rows'][0][k]=v
            with self.assertRaises(ValueError):validate_group(bad,[r])
    def fixture(self):
        w=WordKernel.__new__(WordKernel);w.engine=fixture_arrays();w.ids={'a':0,'b':1};w.cache={};return w
    def test_normalized_wholewordlaw_all_lengths_tail_and_contexts(self):
        w=self.fixture()
        for m,p in itertools.product((1,2,10),(None,'a','b')):
            total=0
            for n in range(1,9):
                for x in itertools.product('ab',repeat=n):
                    s=''.join(x);v=w.word_log(s,m,p);self.assertAlmostEqual(v,math.log(.4)+(n-1)*math.log(.6)-n*math.log(2),places=11);total+=math.exp(v)
            self.assertAlmostEqual(total,1-.6**8,places=11)
    def test_all_tinyline_telescoping(self):
        law=ContinuousLine(['ab ba a','b a bb','a b ab'],('a','b'));w=WordKernel(law.lm.snapshot())
        for words in itertools.product(('a','b','ab','ba'),repeat=3):
            terms,r=w.line_words(words);self.assertLess(abs(r),1e-10);self.assertAlmostEqual(sum(terms),law.log_probability(' '.join(words))-w.engine.word_log(3),places=10)
    def test_alllength_cache_normalization_before_observe(self):
        c=AllLengthCache();vocab=('a','bb','aba');bases=((.2,.3,.5),(.7,.1,.2),(.1,.8,.1))
        for word,ps in zip(vocab,bases):
            before=copy.deepcopy(c.snapshot());values=[c.score(w,math.log(p)) for w,p in zip(vocab,ps)];self.assertEqual(c.snapshot(),before);self.assertAlmostEqual(sum(math.exp(v['cache_log_probability']) for v in values),1,places=14)
            for w,p,v in zip(vocab,ps,values):self.assertAlmostEqual(math.exp(v['cache_log_probability']),(c.counts[w]+20*p)/(c.n+20),places=14)
            c.observe(word)
        self.assertEqual(c.n,3);self.assertEqual(c.score('a',math.log(.1))['prior_total'],3)
    def test_page_group_states_and_singlepage_identity(self):
        group=AllLengthCache();pages={}
        for page,word in [('r','a'),('v','a'),('r','bb'),('v','a')]:
            c=pages.setdefault(page,AllLengthCache());x=c.score(word,math.log(.25));y=group.score(word,math.log(.25))
            if page=='v' and c.n==0:self.assertEqual(x['prior_count'],0);self.assertEqual(y['prior_count'],1)
            c.observe(word);group.observe(word)
        a=AllLengthCache();b=AllLengthCache()
        for w in ('a','bb','a','c'):self.assertEqual(a.score(w,-3),b.score(w,-3));a.observe(w);b.observe(w)
    def test_negative_positive_and_complete_bootstrap_jointgate(self):
        rows=[dict(group=str(i),glyphs=10,gains_bits={'PAGE_over_CONT':1.,'PAGE_over_GROUP':.2,'GROUP_over_CONT':.8},gains_bits_per_glyph={'PAGE_over_CONT':.1,'PAGE_over_GROUP':.02,'GROUP_over_CONT':.08}) for i in range(3)];b=bootstrap(rows,1133);self.assertEqual(decision([b,b]),'PAGE_LOCAL_PREDICTIVE_ADVANTAGE');rows[0]['gains_bits_per_glyph']['PAGE_over_GROUP']=-.5;b=bootstrap(rows,1133);self.assertEqual(decision([b,b]),'LOCAL_CACHE_CRITERION_NOT_MET');self.assertEqual(len(b['indices']),2000)
    def test_invalid_zero_probability_and_support(self):
        c=AllLengthCache()
        for v in (-math.inf,math.nan,1.):
            with self.assertRaises(ValueError):c.score('a',v)
        w=self.fixture()
        with self.assertRaises(ValueError):w.word_log('x',1)
if __name__=='__main__':unittest.main()
