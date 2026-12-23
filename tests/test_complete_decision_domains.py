import unittest
from src.statistics.complete_decision_domains import summarize
class Cases(unittest.TestCase):
    def test_exact_unique(self):self.assertEqual(summarize(['POSSIBLE','IMPOSSIBLE'])['status'],'UNIQUE_IN_COMPLETE_DECISION_SET')
    def test_unknown_not_unique(self):self.assertEqual(summarize(['POSSIBLE','UNKNOWN_CENSORED'])['status'],'UNRESOLVED')
    def test_missing_not_impossible(self):self.assertEqual(summarize(['POSSIBLE',None])['status'],'UNRESOLVED')
    def test_two_positive_certificates_prove_multiple(self):self.assertEqual(summarize(['POSSIBLE','POSSIBLE',None])['status'],'MULTIPLE_PROVED_POSSIBLE')
    def test_empty_complete(self):self.assertEqual(summarize(['IMPOSSIBLE','IMPOSSIBLE'])['status'],'EMPTY_IN_COMPLETE_DECISION_SET')
    def test_unknown_empty_not_rejection(self):self.assertEqual(summarize(['UNKNOWN_CENSORED'])['status'],'UNRESOLVED')
    def test_no_independence_claim(self):self.assertTrue(summarize(['POSSIBLE'])['independent_second_backend_not_implied'])
    def test_invalid_status(self):
        with self.assertRaises(ValueError):summarize(['CENSORED_ZERO'])
if __name__=='__main__':unittest.main()
