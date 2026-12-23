import unittest
from src.statistics.partial_map_prediction import predict_word
S=['a','b'];U=[0,1];T=[[0,'x'],[1,'xy']]
class Tests(unittest.TestCase):
    def test_correct(self):
        self.assertEqual(predict_word('aba',S,U,T,T)['status'],'EXACT')
    def test_abstain(self):
        r=predict_word('ab',S,U,[[0,'x']],T);self.assertEqual(r['status'],'ABSTAIN_UNASSIGNED');self.assertIsNone(r['prediction']);self.assertEqual(r['missing_units'],[1])
    def test_wrong(self):
        self.assertEqual(predict_word('a',S,U,[[0,'y']],T)['status'],'WRONG')
    def test_wrong_concatenation_can_agree(self):
        t=[[0,'x'],[1,'xx']];p=[[0,'xx'],[1,'x']]
        r=predict_word('ab',S,U,p,t);self.assertEqual(r['status'],'EXACT');self.assertEqual(r['wrong_assigned_units'],[0,1])
    def test_unknown(self):
        r=predict_word('ac',S,U,T,T);self.assertEqual(r['status'],'TEACHER_UNDEFINED');self.assertIsNone(r['truth'])
    def test_repeated(self):
        self.assertEqual(predict_word('aaa',S,U,T,T)['truth'],'xxx')
    def test_literal_no_normalization(self):
        self.assertEqual(predict_word('é',['é'],[0],[[0,'x']],[[0,'x']])['status'],'EXACT')
        self.assertEqual(predict_word('é',['é'],[0],[[0,'x']],[[0,'x']])['status'],'TEACHER_UNDEFINED')
    def test_empty_rejected(self):
        with self.assertRaises(ValueError):predict_word('',S,U,T,T)
    def test_duplicate_map_rejected(self):
        with self.assertRaises(ValueError):predict_word('a',S,U,[[0,'x'],[0,'y']],T)
    def test_teacher_inventory_rejected(self):
        with self.assertRaises(ValueError):predict_word('a',S,U,[],[[0,'x']])
if __name__=='__main__':unittest.main()

