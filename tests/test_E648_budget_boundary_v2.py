import unittest
from unittest.mock import patch
from src.statistics.proof_guided_length_search_v2 import search_length_profiles

class BudgetBoundaryTests(unittest.TestCase):
    def test_expiry_between_calls_stays_censored_or_positive(self):
        for microseconds in range(5,205,5):
            counter=[0.0]
            def tick():counter[0]+=1e-6;return counter[0]
            with patch('time.monotonic',side_effect=tick):
                r=search_length_profiles([0,1],list('ab'),[[[[0,'a']]],[[[1,'b']]]],max_seconds=microseconds*1e-6)
            self.assertIn(r['status'],['POSSIBLE','UNKNOWN_CENSORED'])

if __name__=='__main__':unittest.main()
