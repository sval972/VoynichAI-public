import unittest
from src.statistics.exact_decision_consensus import compare,domain_summary
class Cases(unittest.TestCase):
    def test_agreement_confirmed(self):self.assertTrue(compare('POSSIBLE','POSSIBLE')['independently_confirmed'])
    def test_unknown_not_confirmation(self):self.assertEqual(compare('IMPOSSIBLE','UNKNOWN_CENSORED')['status'],'UNRESOLVED')
    def test_missing_not_negative(self):self.assertEqual(compare(None,None)['status'],'UNRESOLVED')
    def test_disagreement_halts(self):
        with self.assertRaises(ValueError):compare('POSSIBLE','IMPOSSIBLE')
    def test_singleton_requires_every_other_candidate(self):self.assertEqual(domain_summary([compare('POSSIBLE','POSSIBLE'),compare('IMPOSSIBLE','UNKNOWN_CENSORED')])['status'],'UNRESOLVED')
    def test_complete_singleton(self):self.assertEqual(domain_summary([compare('POSSIBLE','POSSIBLE'),compare('IMPOSSIBLE','IMPOSSIBLE')])['status'],'SINGLETON_CONFIRMED')
    def test_two_witnesses_prove_ambiguity_despite_other_unknowns(self):self.assertEqual(domain_summary([compare('POSSIBLE','POSSIBLE'),compare('POSSIBLE','POSSIBLE'),compare(None,None)])['status'],'MULTIPLE_CONFIRMED')
    def test_complete_empty(self):self.assertEqual(domain_summary([compare('IMPOSSIBLE','IMPOSSIBLE')])['status'],'EMPTY_CONFIRMED')
if __name__=='__main__':unittest.main()
