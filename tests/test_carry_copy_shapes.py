import unittest,copy
from src.statistics.carry_copy_shapes import shape_parameters,accepts_shape,shape_signature
class Tests(unittest.TestCase):
    def check(self,word,root=':b',e=2,op=':',L=1):return accepts_shape(word,shape_parameters(root,e,op,L))
    def test_carry_admitted(self):self.assertTrue(self.check('CBBB'))
    def test_carry_not_identical(self):self.assertFalse(self.check('CBCB'))
    def test_matching_initial(self):self.assertTrue(self.check('BBBB'))
    def test_absent_operator(self):self.assertTrue(self.check('ABAB',op='z'))
    def test_absent_nonpower(self):self.assertFalse(self.check('ABAA',op='z'))
    def test_none_baseline(self):self.assertTrue(self.check('ABAB',op=None))
    def test_operator_not_initial(self):self.assertTrue(self.check('BBBB',root='b:'))
    def test_operator_not_initial_nonpower(self):self.assertFalse(self.check('CBBB',root='b:'))
    def test_three_blocks(self):self.assertTrue(self.check('CBBBBB',e=3))
    def test_two_initial_copy(self):self.assertTrue(self.check('CCBBBB',root='::b'))
    def test_initial_copy_must_equal(self):self.assertFalse(self.check('CDBBBB',root='::b'))
    def test_all_copy(self):self.assertTrue(self.check('BBBB',root='::'))
    def test_all_copy_not_equal(self):self.assertFalse(self.check('BBBC',root='::'))
    def test_all_copy_fixed_length(self):self.assertFalse(self.check('BBBBBB',root='::',L=4))
    def test_copy_tightens_bound(self):self.assertFalse(self.check('ABCDABCD',L=2))
    def test_larger_tail(self):self.assertTrue(self.check('CABBAB',root=':b',e=2,L=3))
    def test_length_divisibility(self):self.assertFalse(self.check('BBB'))
    def test_empty(self):self.assertFalse(self.check(''))
    def test_bad_root(self):
        with self.assertRaises(ValueError):shape_parameters([],2,None,1)
    def test_bad_exponent(self):
        with self.assertRaises(ValueError):shape_parameters(['a'],1,None,1)
    def test_immutability(self):
        p=shape_parameters(':b',2,':',1);old=copy.deepcopy(p);accepts_shape('CBBB',p);self.assertEqual(p,old)
    def test_signature(self):self.assertEqual(shape_signature(shape_parameters(':b',2,':',1)),(2,2,1,1,1,False))
