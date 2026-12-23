import unittest
from fractions import Fraction as F
from tools.E221_trigram_helpers import count_context,model_weights
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

class Tests(unittest.TestCase):
    def test_uni(self):self.assertEqual(count_context(['abba'],'ab')['unigrams'],{'a':2,'b':2})
    def test_pair(self):self.assertEqual(count_context(['abba'],'ab')['pairs'],{'aa':0,'ab':1,'ba':1,'bb':1})
    def test_triples(self):
        c=count_context(['abba'],'ab')['triples'];self.assertEqual(sum(c.values()),2);self.assertEqual((c['abb'],c['bba']),(1,1))
    def test_boundaries(self):
        c=count_context(['a','b','ab'],'ab');self.assertEqual(sum(c['pairs'].values()),1);self.assertEqual(sum(c['triples'].values()),0)
    def test_empty(self):self.assertEqual(count_context([],'ab')['total'],0)
    def test_normalization_refusal(self):
        with self.assertRaises(ValueError):count_context(['A'],'ab')
    def test_labels_refusal(self):
        for x in ('aa',['ab','c'],[]):
            with self.assertRaises(ValueError):count_context([],x)
    def test_smoothing(self):
        w=model_weights(count_context(['abba'],'ab'),'ab',3)
        self.assertEqual(w[0,1,1],F(4,3));self.assertEqual(w[0,1,0],F(2,3))
    def test_unseen(self):
        w=model_weights(count_context(['abba'],'ab'),'ab',3)
        self.assertEqual((w[0,0,0],w[0,0,1]),(1,1))
    def test_row_sums(self):
        w=model_weights(count_context(['abba'],'ab'),'ab',3)
        self.assertEqual(sum(w[i,] for i in range(2)),2)
        for i in range(2):
            self.assertEqual(sum(w[i,j] for j in range(2)),2)
            for j in range(2):self.assertEqual(sum(w[i,j,k] for k in range(2)),2)
    def test_wrong_counts(self):
        c=count_context(['abba'],'ab');c['triples']['aaa']=True
        with self.assertRaises(ValueError):model_weights(c,'ab',3)
    def test_short_prefix_score(self):
        c=count_context(['abba'],'ab');w=model_weights(c,'ab',3)
        self.assertEqual(ExactNgramKey(count_streams([[0,1]],2,3),w,2,3).score([0,1]),w[0,]*w[0,1])

if __name__=='__main__':unittest.main()
