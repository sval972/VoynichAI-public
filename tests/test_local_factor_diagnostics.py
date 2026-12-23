import unittest
from src.statistics.local_factor_diagnostics import mobius,local_footprint


class LocalFactorTests(unittest.TestCase):
    def test_constant(self):self.assertEqual(mobius({0:7,1:7},1),{0:7,1:0})
    def test_additive(self):
        c=mobius({m:3+2*(m&1)+5*((m>>1)&1) for m in range(4)},2);self.assertEqual(c,{0:3,1:2,2:5,3:0})
    def test_interaction(self):self.assertEqual(mobius({0:0,1:0,2:0,3:4},2)[3],4)
    def test_missing(self):
        with self.assertRaises(ValueError):mobius({0:0},2)
    def test_invalid_bits(self):
        with self.assertRaises(ValueError):mobius({0:0},True)
    def test_no_change(self):self.assertEqual(local_footprint([1,2],[1,2],5),[])
    def test_end_event(self):self.assertEqual(local_footprint([1,2],[1,3],5),[1,2])
    def test_order_zero(self):self.assertEqual(local_footprint([1,2,3],[1,0,3],0),[1])
    def test_overlapping(self):self.assertEqual(local_footprint([1,2,3],[0,0,3],1),[0,1,2])
    def test_empty(self):self.assertEqual(local_footprint([],[],3),[])
    def test_different_lengths(self):
        with self.assertRaises(ValueError):local_footprint([1],[],1)
    def test_bad_order(self):
        with self.assertRaises(ValueError):local_footprint([1],[0],True)


if __name__=='__main__':unittest.main()
