import unittest
from src.statistics.unit_expansion_prediction import predict

class PredictionTests(unittest.TestCase):
    def test_unseen(self):
        self.assertEqual(predict([2],[[[0,'a']]],'COMPLETE',[0])['classification'],'UNSEEN_UNIT_ABSTAIN')
    def test_complete_empty(self):
        self.assertEqual(predict([0],[],'COMPLETE',[0])['classification'],'NO_MODEL_KEYS')
    def test_partial_empty(self):
        self.assertEqual(predict([0],[],'CENSORED',[0])['classification'],'UNKNOWN_NO_RETURNED_KEYS')
    def test_ambiguous_keys_unique_reading(self):
        r=predict([0],[[[0,'a'],[1,'b']],[[0,'a'],[1,'c']]],'COMPLETE',[0,1])
        self.assertTrue(r['certified_model_unique_reading']);self.assertEqual(r['candidate_readings'],['a'])
    def test_partial_single_uncertified(self):
        self.assertFalse(predict([0],[[[0,'wrong']]],'CENSORED',[0])['certified_model_unique_reading'])
    def test_partial_disagreement_proves_ambiguity(self):
        r=predict([0],[[[0,'a']],[[0,'b']]],'CENSORED',[0])
        self.assertEqual(r['classification'],'AMBIGUOUS_PROVED_BY_CANDIDATES')
    def test_unique_complete(self):
        self.assertEqual(predict([0,0],[[[0,'ab']]],'COMPLETE',[0])['candidate_readings'],['abab'])
    def test_missing_key_refused(self):
        with self.assertRaises(ValueError):predict([0],[[[1,'a']]],'COMPLETE',[0])
    def test_invalid_status(self):
        with self.assertRaises(ValueError):predict([0],[],'unknown',[0])
    def test_unchanged_literal(self):
        self.assertEqual(predict([0],[[[0,'a b']]],'COMPLETE',[0])['candidate_readings'],['a b'])

if __name__=='__main__':unittest.main()
