import unittest,random,math,itertools,inspect
from fractions import Fraction as F
import numpy as np
from src.statistics.amount_conditioned_lines import AmountBridge,AmountCensor
from tools.E1139_amount_oracle import ContextAmountOracle
from src.statistics.productive_q_words import START,EOS
from src.statistics.cross_line_collision import statistics

class Tiny:
    glyphs=('a','b');first={'a':F(2,3),'b':F(1,3)}
    def row(self,h):
        k=sum(map(ord,''.join(h)))%4
        if h[-1]==' ':return {'a':F(1+k,6),'b':F(5-k,6)}
        weights=[1,2,3,4];weights=weights[k:]+weights[:k];return dict(zip(('a','b',' ',EOS),map(lambda x:F(x,10),weights)))

def raw(law,line):
    p=law.first[line[0]];h=(START,line[0])
    for u in [*line[1:],EOS]:p*=law.row(h)[u];h=(h[-1],u)
    return p

def all_lines(N,K):
    for us in itertools.product('ab',repeat=N):
        for cuts in itertools.combinations(range(1,N),K-1):yield ''.join((' ' if i in cuts else '')+u for i,u in enumerate(us))

class AmountTests(unittest.TestCase):
    def test_all_tiny_strings_every_NK_exact_normalizers(self):
        law=Tiny();p=AmountBridge(law,5,5);o=ContextAmountOracle(law,5,5)
        for N in range(1,6):
            for K in range(1,N+1):
                z=sum((raw(law,s) for s in all_lines(N,K)),F(0));self.assertAlmostEqual(p.normalizer(N,K),float(z),places=13);self.assertAlmostEqual(o.normalizer(N,K),float(z),places=13);self.assertEqual(sum((raw(law,s)/z for s in all_lines(N,K)),F(0)),1)

    def test_independent_exact_seed_string_density_and_rng_replay(self):
        law=Tiny();p=AmountBridge(law,9,6);o=ContextAmountOracle(law,9,6)
        for N,K in ((1,1),(3,3),(5,1),(7,4),(9,6)):
            for seed in range(30):
                a=random.Random(seed);b=random.Random(seed);x=p.sample(a,N,K);y=o.sample(b,N,K);self.assertEqual(x['line'],y['line']);self.assertEqual(x['sampled_cuts'],y['sampled_cuts']);self.assertEqual(a.getstate(),b.getstate());self.assertAlmostEqual(x['conditional_log_probability'],y['conditional_log_probability'],places=12);self.assertAlmostEqual(x['raw_full_log_probability'],math.log(float(raw(law,x['line']))),places=12);self.assertLessEqual(x['trace_residual'],1e-9)

    def test_forced_counts_rare_positive_events(self):
        class Rare(Tiny):
            first={'a':1-F(1,10**120),'b':F(1,10**120)}
            def row(self,h):
                t=F(1,10**120)
                if h[-1]==' ':return {'a':1-t,'b':t}
                return {'a':(1-t)/2,'b':t/2,' ':F(1,4),EOS:F(1,4)}
        p=AmountBridge(Rare(),6,6)
        for N,K in ((1,1),(6,6),(6,1)):
            x=p.sample(random.Random(1139),N,K);self.assertEqual(len(x['line'].replace(' ','')),N);self.assertEqual(len(x['line'].split(' ')),K);self.assertTrue(math.isfinite(x['conditional_log_probability']))

    def test_amounts_only_not_target_content_or_word_lengths(self):
        self.assertEqual(tuple(inspect.signature(AmountBridge.sample).parameters),('self','rng','N','K'));p=AmountBridge(Tiny(),8,4);samples={p.sample(random.Random(i),8,4)['line'] for i in range(20)};self.assertGreater(len(samples),1);self.assertGreater(len({tuple(map(len,s.split(' '))) for s in samples}),1)
        for s in samples:self.assertEqual(len(s.replace(' ','')),8);self.assertEqual(len(s.split(' ')),4)

    def test_support_dimensions_and_bad_probability_refused(self):
        for N,K in ((0,0),(257,3),(8,65),(4,5)):
            with self.assertRaises(ValueError):AmountBridge(Tiny(),N,K)
        p=AmountBridge(Tiny(),5,5)
        for N,K in ((6,2),(2,3),(0,1)):
            with self.assertRaises(AmountCensor):p.sample(random.Random(0),N,K)
        class Bad(Tiny):
            def row(self,h):return {u:p/2 for u,p in super().row(h).items()}
        with self.assertRaises(AssertionError):AmountBridge(Bad(),3,2)

    def test_crossline_collision_and_exact_opportunities(self):
        observed=statistics(['aa bb cc','aa dd ee']);alternative=statistics(['ab ba cc','ad de ee']);self.assertEqual([observed[k] for k in ('words','glyphs','all_pairs')],[alternative[k] for k in ('words','glyphs','all_pairs')]);self.assertGreater(observed['C'],alternative['C'])

if __name__=='__main__':unittest.main()
