import unittest
from collections import Counter
from fractions import Fraction
from itertools import permutations
from src.statistics.conditional_boundary_information import expected_table, observed_table, dense, scale_expected, reference_draw, quantile, summarize_draws
from src.statistics.boundary_information import information_decomposition

class TestConditionalBoundaryInformation(unittest.TestCase):
    def test_empty(self):self.assertEqual(expected_table([[]],'FREE'),{})
    def test_one_word(self):self.assertEqual(expected_table([[(0,1)]],'FIXED_EDGE'),{})
    def test_two_fixed(self):self.assertEqual(expected_table([[(0,1),(2,3)]],'FIXED_EDGE'),{(0,3):Fraction(1)})
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):expected_table([],'other')
    def test_all_same(self):self.assertEqual(expected_table([[(1,2)]*5],'FREE'),{(1,2):Fraction(4)})
    def test_no_cross_line(self):self.assertEqual(observed_table([[(0,1)],[(2,3)]]),{})
    def test_deterministic_seed(self):
        lines=[[(0,1),(1,2),(2,0),(0,2)]]
        self.assertEqual(reference_draw(lines,'FREE',713),reference_draw(lines,'FREE',713))
    def test_fixed_endpoints(self):
        lines=[[(0,0),(1,1),(2,2),(3,3)]]
        for seed in range(20):
            table,_=reference_draw(lines,'FIXED_EDGE',seed)
            self.assertEqual(sum(v for (a,b),v in table.items() if a==0),1)
            self.assertEqual(sum(v for (a,b),v in table.items() if b==3),1)
            self.assertFalse(any(b==0 or a==3 for a,b in table))
    def test_exact_expectations(self):
        fixtures=[[],[(0,0)],[(0,1),(1,0)],[(0,0),(1,1),(0,0)],
                  [(0,1),(1,2),(2,0),(0,1)],[(0,0),(0,1),(1,0),(1,1),(2,2)]]
        for words in fixtures:
            for mode in ('FREE','FIXED_EDGE'):
                orders=list(permutations(range(len(words)))) if mode=='FREE' else [tuple([0]+list(p)+[len(words)-1]) for p in permutations(range(1,len(words)-1))] if len(words)>=2 else [tuple(range(len(words)))]
                sums=Counter()
                for order in orders:sums.update(observed_table([[words[i] for i in order]]))
                truth={pair:Fraction(v,len(orders)) for pair,v in sorted(sums.items())}
                self.assertEqual(expected_table([words],mode),truth)
    def test_scale(self):
        matrix,d=scale_expected({(0,1):Fraction(1,3),(1,0):Fraction(1,2)},2)
        self.assertEqual((matrix,d),([[0,2],[3,0]],'6'))
    def test_information_nonlinearity(self):
        words=[(0,0),(1,1),(2,0)]; classes=[0]*3
        vals=[information_decomposition(dense(observed_table([[words[i] for i in p]]),3),classes,classes)['total'] for p in permutations(range(3))]
        matrix,_=scale_expected(expected_table([words],'FREE'),3)
        self.assertNotAlmostEqual(sum(vals)/len(vals),information_decomposition(matrix,classes,classes)['total'])
    def test_quantiles(self):self.assertEqual(quantile([0,10],.25),2.5)
    def test_rank_ties(self):
        r=summarize_draws({'x':1},[{'x':1-1e-12},{'x':0}],1e-11)['x']
        self.assertEqual(r['upper_rank'],2/3)
    def test_empty_draws_rejected(self):
        with self.assertRaises(ValueError):summarize_draws({'x':1},[],1e-11)

if __name__=='__main__':unittest.main()
