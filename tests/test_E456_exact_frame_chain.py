import unittest
from fractions import Fraction as F
from tools.E456_exact_frame_chain import compose,inverse
class ChainTests(unittest.TestCase):
    def test_identity(self):
        a=[['2','1/4','3'],['1/8','3','4']];self.assertEqual(compose([[1,0,0],[0,1,0]],a),[[F(v) for v in r] for r in a])
    def test_order(self):
        self.assertEqual(compose([[2,0,10],[0,3,20]],[[1,0,5],[0,1,7]]),[[F(2),F(0),F(20)],[F(0),F(3),F(41)]])
    def test_inverse(self):
        a=[['2','1/4','3'],['1/8','3','4']];self.assertEqual(compose(inverse(a),a),[[F(1),F(0),F(0)],[F(0),F(1),F(0)]])
    def test_singular_or_binary_float(self):
        with self.assertRaises(ValueError):inverse([[1,2,3],[2,4,5]])
        with self.assertRaises(ValueError):compose([[1.,0,0],[0,1,0]],[[1,0,0],[0,1,0]])
if __name__=='__main__':unittest.main()
