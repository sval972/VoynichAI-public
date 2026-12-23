import unittest
from src.statistics.closed_lexicon_refinement import refine,solve_closed


class ClosedRefinementTests(unittest.TestCase):
    def test_empty(self):self.assertEqual(solve_closed([],[])['keys'],[[]])
    def test_invalid(self):
        for q,d in [([''],['a']),([1],['a']),(['a'],[None])]:
            with self.assertRaises(ValueError):refine(q,d)
    def test_unequal_refused_not_zero(self):
        r=solve_closed(['x'],['a','b']);self.assertTrue(r['status'].startswith('REFUSED'));self.assertNotIn('keys',r)
    def test_unit_count_contradiction(self):self.assertEqual(solve_closed(['xx'],['ab'])['keys'],[])
    def test_position_contradiction(self):self.assertEqual(solve_closed(['xx','xy'],['aa','bb'])['keys'],[])
    def test_symmetric(self):
        r=solve_closed(['x','y'],['a','b']);self.assertEqual(len(r['keys']),2);self.assertEqual(r['partition_bijection_bound'],2)
    def test_forced(self):
        r=solve_closed(['xx','xy'],['aa','ab']);self.assertEqual(r['keys'],[[['x','a'],['y','b']]])
    def test_multiplicity_irrelevant(self):self.assertEqual(solve_closed(['x','x'],['a'])['keys'],[[['x','a']]])
    def test_censor(self):
        r=solve_closed(['x','y','z'],['a','b','c'],2);self.assertFalse(r['complete']);self.assertIsNone(r['keys'])
    def test_cap_validation(self):
        for cap in [0,-1,True,1.5]:
            with self.assertRaises(ValueError):solve_closed(['x'],['a'],cap)
    def test_disconnected_same_length(self):
        r=solve_closed(['xx','yy','zz'],['aa','bb','cc']);self.assertEqual(len(r['keys']),6)
    def test_shared_labels_do_not_seed_matches(self):
        self.assertEqual(solve_closed(['aa','ab'],['bb','ba'])['keys'],[[['a','b'],['b','a']]])


if __name__=='__main__':unittest.main()
