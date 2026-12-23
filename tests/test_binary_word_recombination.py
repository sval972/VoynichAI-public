import unittest,itertools,math,tempfile
from collections import Counter,defaultdict
from fractions import Fraction as F
from pathlib import Path
from unittest.mock import patch
from src.statistics import binary_word_recombination as p
from tools import binary_recombination_oracle as a
from tools import E1165_io as io

class TestParts(unittest.TestCase):
    def test_exact_marginals_pushforwards_and_multiple_cuts(self):
        counts=Counter({'abab':3,'ab':2,'ba':4,'bba':1,'a':9});x=p.PartModel(counts);y=a.PartModel(counts)
        self.assertEqual(x.snapshot(),y.snapshot());joint=defaultdict(F)
        for w,n in counts.items():
            if len(w)>1:
                for i in range(1,len(w)):joint[w[:i],w[i:]]+=F(n,len(w)-1)
        surface=Counter()
        for (l,r),v in joint.items():surface[l+r]+=v
        self.assertEqual(dict(surface),{w:F(n) for w,n in counts.items() if len(w)>1})
        support={l+r for l in x.prefix for r in x.suffix};total=F(0);starts=defaultdict(F)
        for w in support:
            num=sum(x.prefix[w[:i]]*x.suffix[w[i:]] for i in range(1,len(w)));q=F(num,(x.n*x.D)**2);total+=q;starts[w[0]]+=q
            self.assertAlmostEqual(x.score(w)['conditional_remainder_log_probability'],y.score(w)['conditional_remainder_log_probability'],places=12)
        self.assertEqual(total,1);self.assertEqual(dict(starts),{c:F(n,x.n*x.D) for c,n in x.first.items()})
        self.assertGreater(sum(x.prefix['abab'[:i]]*x.suffix['abab'[i:]]>0 for i in range(1,4)),1)

    def test_first_matching_fallback_and_singletons(self):
        x=p.PartModel(Counter({'ab':2,'ac':1,'bb':2,'a':7}));self.assertIsNone(x.score('z'));self.assertIsNone(x.copy_log('z'))
        self.assertEqual(x.score('a')['conditional_remainder_log_probability'],-math.inf)
        support={l+r for l in x.prefix for r in x.suffix};base_first={'a':F(1,5),'b':F(1,2),'z':F(3,10)}
        for c in ('a','b'):
            total=sum(F(x.score(w)['recomb_numerator'],x.n*x.D*x.first[c])*base_first[c] for w in support if w[0]==c)
            self.assertEqual(total,base_first[c])
        self.assertEqual(sum(base_first.values()),1);self.assertEqual(x.singletons,7)

    def test_opposed_pairing_vs_product_controls(self):
        # length2 gives unambiguous parts; balanced Cartesian joint is exactly product.
        independent=p.PartModel(Counter({'aa':1,'ab':1,'ba':1,'bb':1}))
        for w in ('aa','ab','ba','bb'):self.assertAlmostEqual(independent.score(w)['conditional_remainder_log_probability'],independent.copy_log(w),places=12)
        paired=p.PartModel(Counter({'aa':2,'bb':2}))
        self.assertEqual(paired.copy_log('ab'),-math.inf);self.assertGreater(paired.score('ab')['raw_recomb_probability'],0)
        # Supplied independent new forms earn finite product scores versus zero intact mass.
        self.assertLess(paired.score('aa')['conditional_remainder_log_probability'],paired.copy_log('aa'))

    def test_fit_barrier_and_no_query_updates(self):
        rows=[dict(group='g0',fold=0,source_index=0,locus='l0',line='aa bb aa'),dict(group='g1',fold=1,source_index=1,locus='l1',line='cc dd cc')]
        one=p.fitting_counts(rows,['g1'],0);self.assertEqual(one,a.fitting_counts(rows,['g1'],0));self.assertNotIn('aa',one[0])
        for module in (p,a):
            with self.assertRaises(AssertionError):module.fitting_counts(rows,['g0'],0)
        x=p.PartModel(one[0]);before=x.snapshot()
        for w in ('cc','cd','zz','c'):x.score(w);x.copy_log(w)
        self.assertEqual(x.snapshot(),before)

    def test_support_and_conjunction(self):
        x=p.PartModel(Counter({'aa':1000}));self.assertFalse(x.ready());self.assertIsNone(x.novelty())
        yes={'summary':{k:dict(mean=.02,low=.001) for k in p.CONTRASTS}}
        self.assertEqual(p.decision([yes,yes]),'TWO_PART_RECOMBINATION_ADVANTAGE')
        no={'summary':dict(yes['summary'])};no['summary']['RECOMB_over_COPY']=dict(mean=.005,low=.001)
        self.assertEqual(p.decision([yes,no]),'RECOMBINATION_CRITERION_NOT_MET')
        for counts in (Counter({'a':2}),Counter({'aa':-1}),Counter({'a'*65:1})):
            for module in (p,a):
                with self.assertRaises(AssertionError):module.PartModel(counts)

    def test_source_scope_and_exclusive_marker(self):
        self.assertFalse(io.allowed('results/E1111/v1/ZL_EVA/occurrences.jsonl.gz'))
        with tempfile.TemporaryDirectory(dir=io.R/'tmp') as d:
            rel=Path(d).relative_to(io.R).as_posix();io.write(f'{rel}/producer_ZL_EVA_started.json',{})
            with patch.object(Path,'read_bytes',side_effect=AssertionError('No source I/O')):
                with self.assertRaises(FileExistsError):io.source(rel,'producer','ZL_EVA',dict(sources=io.SOURCES))
                with self.assertRaises(PermissionError):io.source(rel,'third','ZL_EVA',dict(sources=io.SOURCES))
