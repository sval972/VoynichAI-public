import unittest
from src.statistics.partial_unit_expansion_feasibility import feasible_word
class PartialTests(unittest.TestCase):
    def test_known_wrong(self):
        self.assertEqual(feasible_word([0],'b',{0:'a'})['classification'],'INFEASIBLE_COMPLETE_LOCAL')
    def test_unknown_before_known(self):
        r=feasible_word([1,0],'ba',{0:'a'})
        self.assertEqual(r['witness_added_values'],[[1,'b']])
    def test_unknown_injective_collision(self):
        self.assertEqual(feasible_word([1],'a',{0:'a'})['classification'],'INFEASIBLE_COMPLETE_LOCAL')
    def test_repeated_unknown(self):
        self.assertEqual(feasible_word([1,1],'abab',{0:'x'})['witness_added_values'],[[1,'ab']])
    def test_censored_not_impossible(self):
        self.assertEqual(feasible_word([1,2],'abc',{0:'x'},max_nodes=1)['classification'],'UNKNOWN_CENSORED')
    def test_known_values_immutable(self):
        fixed={0:'a'};feasible_word([1,0],'ba',fixed);self.assertEqual(fixed,{0:'a'})
    def test_invalid_fixed(self):
        for fixed in [{True:'a'},{0:'a',1:'a'},{0:''}]:
            with self.assertRaises(ValueError):feasible_word([0],'a',fixed)
    def test_orphan_mark_literal_allowed(self):
        r=feasible_word([0,1],'a\u0301',{0:'a'})
        self.assertEqual(r['witness_added_values'],[[1,'\u0301']])
if __name__=='__main__':unittest.main()
