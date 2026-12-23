import unittest
from fractions import Fraction as F
from itertools import product
from src.statistics.exact_ngram_key import count_streams, ExactNgramKey
from src.statistics.exact_bigram_key import ExactBigramKey, count_streams as old_counts


def weights(K=3, order=3):
    return {t: F(sum((i+2)*(j+1) for j, i in enumerate(t))+1, 19)
            for n in range(1, order+1) for t in product(range(K), repeat=n)}


class Tests(unittest.TestCase):
    def graph(self, streams=([0, 1, 0, 2],), K=3, order=3):
        return ExactNgramKey(count_streams(streams, K, order), weights(K, order), K, order)
    def test_empty(self): self.assertEqual(self.graph([]).score([0,1,2]), 1)
    def test_single(self): self.assertEqual(count_streams([[2]],3,3), {(2,):1})
    def test_pair(self): self.assertEqual(count_streams([[2,1]],3,3), {(2,):1,(2,1):1})
    def test_triple(self): self.assertEqual(count_streams([[2,1,0]],3,3), {(2,):1,(2,1):1,(2,1,0):1})
    def test_boundary(self): self.assertEqual(count_streams([[0,1],[2,0]],3,3), {(0,):1,(0,1):1,(2,):1,(2,0):1})
    def test_repeat(self): self.assertEqual(count_streams([[1]*5],3,3), {(1,):1,(1,1):1,(1,1,1):3})
    def test_order2(self): self.assertEqual(count_streams([[0,1,2,1]],3,2), {(0,):1,(0,1):1,(1,2):1,(2,1):1})
    def test_old_score(self):
        w=weights(3,2);streams=[[0,1,0,2],[],[2,2]]
        old=ExactBigramKey(old_counts(streams,3), [w[i,] for i in range(3)], [[w[i,j] for j in range(3)] for i in range(3)])
        self.assertEqual(self.graph(streams,order=2).score([2,0,1]),old.score([2,0,1]))
    def test_swap(self):
        g=self.graph();self.assertEqual(g.swap_ratio([0,1,2],0,1),g.score([1,0,2])/g.score([0,1,2]))
    def test_duplicate_overlap(self):
        g=self.graph([[0,0,1,1,0]]);self.assertEqual(g.swap_ratio([0,1,2],0,1),g.score([1,0,2])/g.score([0,1,2]))
    def test_unused(self): self.assertEqual(self.graph([[0]]).swap_ratio([0,1,2],1,2),1)
    def test_reverse_swap(self): self.assertEqual(self.graph().swap_ratio([0,1,2],0,2),self.graph().swap_ratio([0,1,2],2,0))
    def test_bad_order(self):
        for o in (True,1,4):
            with self.assertRaises(ValueError):count_streams([[0]],3,o)
    def test_bad_symbols(self):
        for s in ([[True]],[[3]],[[-1]],['a']):
            with self.assertRaises(ValueError):count_streams(s,3,3)
    def test_bad_counts(self):
        for c in ({(0,):-1},{(0,):True},{(0,0,0,0):1},{(3,):1}):
            with self.assertRaises(ValueError):ExactNgramKey(c,weights(),3,3)
    def test_bad_weights(self):
        for value in (0,-1,True,0.5):
            w=weights();w[0,]=value
            with self.assertRaises(ValueError):ExactNgramKey({},w,3,3)
        w=weights();del w[0,0,0]
        with self.assertRaises(ValueError):ExactNgramKey({},w,3,3)
    def test_bad_key(self):
        for k in ([0,0,2],[0,1],[True,1,2]):
            with self.assertRaises(ValueError):self.graph().score(k)
    def test_bad_swap_cap(self):
        g=self.graph()
        for a,b in ((0,0),(True,1),(-1,1),(0,3)):
            with self.assertRaises(ValueError):g.swap_ratio([0,1,2],a,b)
        with self.assertRaises(ValueError):g.search([0,1,2],True)
    def test_ties(self):
        w={t:F(1) for t in weights()};g=ExactNgramKey({(0,):1},w,3,3)
        self.assertEqual(g.best_swap([0,1,2]),(None,F(1)))
        self.assertEqual(len(g.search([0,1,2])['trajectory']),1)
    def test_strict_and_cap(self):
        g=self.graph();r=g.search([0,1,2]);self.assertTrue(r['converged'])
        self.assertTrue(all(t['ratio']>1 for t in r['trajectory'][1:]))
        r=g.search([0,1,2],0);self.assertEqual(len(r['trajectory']),1)
        self.assertEqual(r['converged'],g.best_swap([0,1,2])[0] is None)

if __name__=='__main__':unittest.main()
