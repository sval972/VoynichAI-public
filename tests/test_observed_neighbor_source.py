import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.observed_neighbor_source import ObservedNeighborSource as Source,contiguous_pairs,predecessors

class NeighborTests(unittest.TestCase):
    def setUp(self):self.s=Source({'a':3,'b':1},{('a','a'):2,('a','b'):1,('b','a'):1})
    def test_row_mass(self):
        w=self.s.weights({'a':F(1)});self.assertEqual(sum(w['observed_counts_component'].values(),F())+w['backoff_coefficient'],1)
    def test_uncertain_mass(self):
        w=self.s.weights({'a':F(1,3),'b':F(2,3)});self.assertEqual(sum(w['observed_counts_component'].values(),F())+w['backoff_coefficient'],1)
    def test_unseen_backoff(self):self.assertEqual(self.s.weights({'unknown':F(1)}),self.s.global_weights())
    def test_marginal_differs_from_oracle(self):
        s=Source({'a':1,'b':1},{('a','a'):10,('b','b'):10});mix=s.weights({'a':F(1,2),'b':F(1,2)});truth=s.weights({'a':F(1)});self.assertLess(s.probability('a',mix),s.probability('a',truth))
    def test_linear_posterior_marginal(self):
        w=self.s.weights({'a':F(1,3),'b':F(2,3)});self.assertEqual(self.s.probability('a',w),self.s.probability('a',self.s.weights({'a':1}))/3+2*self.s.probability('a',self.s.weights({'b':1}))/3)
    def test_EOS_complete_plus_survival(self):
        w=self.s.weights({'a':F(1,3),'b':F(2,3)});complete=sum((self.s.probability(''.join(x),w) for n in range(7) for x in product('ab',repeat=n)),F());survival=sum((self.s.source.prefix_probability(''.join(x)) for x in product('ab',repeat=7)),F())/10;self.assertEqual(complete+survival,1)
    def test_global_matches_prior(self):self.assertEqual(self.s.probability('a',self.s.global_weights()),F(9,10)*self.s.lexical['a']+self.s.source.probability('a')/10)
    def test_zero_weight_ignored(self):self.assertEqual(self.s.weights({'a':F(1),'b':F()}),self.s.weights({'a':F(1)}))
    def test_bad_sum(self):
        with self.assertRaises(ValueError):self.s.weights({'a':F(1,2)})
    def test_negative_weight(self):
        with self.assertRaises(ValueError):self.s.weights({'a':F(2),'b':F(-1)})
    def test_float_rejected(self):
        with self.assertRaises(ValueError):self.s.weights({'a':1.0})
    def test_empty_posterior(self):
        with self.assertRaises(ValueError):self.s.weights({})
    def test_invalid_pair_vocab(self):
        with self.assertRaises(ValueError):Source({'a':1},{('a','z'):1})
    def test_invalid_pair_count(self):
        with self.assertRaises(ValueError):Source({'a':1},{('a','a'):0})
    def test_exact_counts(self):self.assertEqual(self.s.model_counts()['pair_rows'][0],{'previous_word':'a','total':3,'following':[{'word':'a','count':2},{'word':'b','count':1}]})
    def test_run_barriers(self):
        runs=[dict(run_id='r1',record_ids=['a','b']),dict(run_id='r2',record_ids=['c','d'])];self.assertEqual(contiguous_pairs(runs,dict(a=0,b=1,c=2,d=3),[0,1,2,3]),[(0,1,'r1'),(2,3,'r2')])
    def test_fit_both_members(self):self.assertEqual(contiguous_pairs([dict(run_id='r',record_ids=['a','b','c'])],dict(a=0,b=1,c=2),[0,2]),[])
    def test_predecessor_reset(self):self.assertEqual(predecessors([dict(run_id='r1',record_ids=['a','b']),dict(run_id='r2',record_ids=['c'])],dict(a=0,b=1,c=2)),{1:dict(source_index=0,run_id='r1')})
    def test_duplicate_run_word_invalid(self):
        with self.assertRaises(ValueError):predecessors([dict(run_id='r1',record_ids=['a']),dict(run_id='r2',record_ids=['a'])],dict(a=0))
    def test_unicode_unchanged(self):self.assertNotEqual(Source({'é':1,'e\u0301':2},{}).lexical['é'],Source({'é':1,'e\u0301':2},{}).lexical['e\u0301'])

if __name__=='__main__':unittest.main()
