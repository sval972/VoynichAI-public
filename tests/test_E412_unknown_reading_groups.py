import unittest
from tools.E412_unknown_reading_groups import group_unknown
class Unknown(unittest.TestCase):
    def test_unknown_truth(self):
        r=group_unknown([dict(plaintext_words=['AB'])],'COMPLETE');self.assertTrue(r['model_unique_reading']);self.assertFalse(r['historical_reading_certified']);self.assertEqual(r['historical_truth'],'UNKNOWN')
    def test_key_vs_reading(self):
        r=group_unknown([dict(plaintext_words=['AB']),dict(plaintext_words=['AB'])],'COMPLETE');self.assertFalse(r['model_unique_key']);self.assertTrue(r['model_unique_reading'])
    def test_censored(self):
        r=group_unknown([dict(plaintext_words=['AB'])],'CENSORED');self.assertFalse(r['model_unique_reading']);self.assertEqual(r['classification'],'CENSORED')
    def test_no_fit(self):self.assertEqual(group_unknown([],'COMPLETE')['classification'],'NO_FIT')
