import unittest
from src.statistics.unit_expansion_boundary_diagnostic import compare
class BoundaryTests(unittest.TestCase):
    def test_unexercised(self):
        self.assertEqual(compare([0],{0:'a',1:'b'},{0:'a',1:'c'})['classification'],'DIFFERENCES_NOT_EXERCISED')
    def test_masked_boundary(self):
        r=compare([0,1],{0:'a',1:'bc'},{0:'ab',1:'c'})
        self.assertEqual(r['classification'],'BOUNDARY_SHIFT_MASKED_IN_WORD')
        self.assertEqual(r['true_reading'],r['candidate_reading'])
        self.assertEqual(r['true_boundaries'],[0,1,3]);self.assertEqual(r['candidate_boundaries'],[0,2,3])
    def test_wrong_reading(self):
        self.assertEqual(compare([0,1],{0:'a',1:'b'},{0:'x',1:'b'})['classification'],'CHANGED_WORD_READING')
    def test_unseen(self):
        self.assertEqual(compare([2],{0:'a'},{0:'b'})['classification'],'UNSEEN_UNIT_ABSTAIN')
    def test_identical(self):
        self.assertEqual(compare([0,0],{0:'ab'},{0:'ab'})['true_boundaries'],[0,2,4])
    def test_invalid_values_and_domain(self):
        for a,b in [({0:'a'},{1:'a'}),({0:''},{0:'a'})]:
            with self.assertRaises(ValueError):compare([0],a,b)
if __name__=='__main__':unittest.main()
