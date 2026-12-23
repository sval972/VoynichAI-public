import itertools
import unittest
from fractions import Fraction as F
from math import comb
from src.statistics.q_prefix_conditioning import collect,measure,support,holm
from src.statistics.conditional_layout import distribution
from src.statistics.hypergeometric_recurrence_reference import recurrence_weights

def cells(n,y,k,a):
    return dict(interior_r=n-y-k+a,interior_m=k-a,last_r=y-a,last_m=a)

class QPrefixTests(unittest.TestCase):
    def test_every_small_margin_against_label_assignments(self):
        for n in range(7):
            for y in range(n+1):
                for k in range(n+1):
                    law={a:p for a,p in recurrence_weights(n,y,k)}
                    observed={a:0 for a in law}
                    for chosen in itertools.combinations(range(n),k):
                        observed[sum(i<y for i in chosen)]+=1
                    for a,p in law.items():
                        c=cells(n,y,k,a)
                        lo,weights,den,mean=distribution(c)
                        self.assertEqual({lo+i:F(w,den) for i,w in enumerate(weights)},law)
                        self.assertEqual(p,F(observed[a],comb(n,k)))

    def test_exact_tilt_likelihood_and_convolution(self):
        table=dict(counts=cells(4,2,2,2))
        result=measure([table])
        # Null weights at 0,1,2 are 1,4,1; tilted weights1,8,4.
        self.assertEqual(F(result['upper_tail']['exact']),F(1,6))
        self.assertEqual(F(result['likelihood_ratio_or2']['exact']),F(24,13))
        combined=measure([table,table])
        self.assertEqual(F(combined['upper_tail']['exact']),F(1,36))
        self.assertEqual(F(combined['likelihood_ratio_or2']['exact']),F(24,13)**2)

    def test_composition_control_vs_neighbor_control(self):
        composed=measure([dict(counts=cells(16,12,12,9)),dict(counts=cells(16,4,4,1))])
        self.assertEqual(F(composed['excess']['exact']),0)
        self.assertLess(F(composed['likelihood_ratio_or2']['exact']),1)
        neighbor=measure([dict(counts=cells(16,8,8,6))])
        self.assertGreater(F(neighbor['likelihood_ratio_or2']['exact']),1)
        self.assertGreater(F(neighbor['excess']['exact']),0)

    def test_deterministic_and_empty(self):
        for table in (cells(0,0,0,0),cells(5,0,2,0),cells(5,5,3,3)):
            result=measure([dict(counts=table)])
            self.assertEqual(F(result['likelihood_ratio_or2']['exact']),1)
            self.assertEqual(F(result['upper_tail']['exact']),1)
        self.assertEqual(F(measure([])['likelihood_ratio_or2']['exact']),1)

    def test_skeleton_endings_and_original_barriers(self):
        rows=[]
        for i,words in enumerate((['ay','qa','a'],['a','q','qy'])):
            rows.append((i,dict(split='train',tokens=words,units=[],page='f1r',folio_group='f1',locus_id='f1r.'+str(i+1))))
        strata,ledger=collect(rows,'EVA')
        self.assertEqual(len(ledger),4)
        self.assertEqual(sum(r['excluded'] for r in ledger),1)
        self.assertEqual(sum(s['n'] for s in strata),3)
        for base in itertools.product('ayq',repeat=2):
            self.assertEqual(('q',)+base,tuple('q')+base)
            self.assertEqual((('q',)+base)[-1],base[-1])

    def test_role_and_q_strip_exactly_once(self):
        row=dict(split='train',tokens=['ay','qqa','qa','a'],units=[],page='f1r',folio_group='f1',locus_id='f1r.1')
        strata,ledger=collect([(0,row)],'EVA')
        self.assertEqual(ledger[0]['base'],('q','a'))
        self.assertEqual([r['role'] for r in ledger],['SECOND','INTERIOR','LAST'])

    def test_holm_related_tests_conservative(self):
        self.assertEqual(holm([F(1,100)]*4),[F(1,25)]*4)
        self.assertEqual(holm([F(1),F(1,100),F(1,20),F(1,10)]),[F(1),F(1,25),F(3,20),F(1,5)])

if __name__=='__main__':
    unittest.main()
