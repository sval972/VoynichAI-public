import unittest
from fractions import Fraction as F
from src.statistics.fixed_rule_drift import *

class Tests(unittest.TestCase):
    def test_roundtrip(self):self.assertEqual(decode(encode([4,0,1,3,2])),[4,0,1,3,2])
    def test_empty(self):self.assertEqual(decode(encode([])),[])
    def test_code_refusal(self):
        for w in (['a','a'],['a','bb'],['']):
            with self.assertRaises(ValueError):code(w)
    def test_payload_refusal(self):
        for p in ([True],[-1],[5]):
            with self.assertRaises(ValueError):encode(p)
    def test_stream_refusal(self):
        for s in ('a','baa'):
            with self.assertRaises(ValueError):decode(s)
    def test_probability_refusal(self):
        for p in ([.5,.5],[True,0],[-1,2],[F(1,3),F(1,3)]):
            with self.assertRaises(ValueError):validate_probability(p)
    def test_time_refusal(self):
        for n in (-1,True,.5):
            with self.assertRaises(ValueError):state([1,0],n)
        with self.assertRaises(ValueError):mean_state([1,0],0)
    def test_initial(self):self.assertEqual(state([1,0],0),(1,0))
    def test_one_step(self):self.assertEqual(state([1,0],1),(F(3,4),F(1,4)))
    def test_stationary(self):self.assertEqual(state(INITIALS['stationary'],100),INITIALS['stationary'])
    def test_prefix(self):self.assertEqual(mean_state([1,0],2),(F(7,8),F(1,8)))
    def test_graph(self):self.assertEqual(graph()['degrees'],[2,2,2,3,1]);self.assertTrue(graph()['connected'])
    def test_correlation(self):
        self.assertEqual(statistics(state([1,0],1))['degree_frequency_correlation_squared'],F(64,65));self.assertEqual(statistics(INITIALS['stationary'])['degree_frequency_correlation_squared'],F(9,10))
    def test_symbol_usage(self):self.assertEqual(statistics(state([1,0],1))['expected_symbol_counts']['b'],F(21,16))

if __name__=='__main__':unittest.main()
