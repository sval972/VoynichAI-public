import unittest
from src.corpus.fixed_leaf_quadrants import quadrant_boxes
class Tests(unittest.TestCase):
    def test_order(self):self.assertEqual([n for n,b in quadrant_boxes(80,80)],['top_left','top_right','bottom_left','bottom_right'])
    def test_exact_even(self):self.assertEqual(quadrant_boxes(80,120)[0][1],(0,0,42,63))
    def test_odd(self):self.assertEqual(quadrant_boxes(81,121)[-1][1],(38,57,81,121))
    def test_small(self):self.assertEqual(quadrant_boxes(2,2)[-1][1],(1,1,2,2))
    def test_cover(self):
        for w,h in [(2,3),(17,11),(80,121)]:
            boxes=quadrant_boxes(w,h)
            for y in range(h):
                for x in range(w):self.assertTrue(any(a<=x<c and b<=y<d for n,(a,b,c,d) in boxes))
    def test_bounds(self):
        for w,h in [(2,2),(81,121),(5598,6987)]:
            for n,(a,b,c,d) in quadrant_boxes(w,h):self.assertTrue(0<=a<c<=w and 0<=b<d<=h)
    def test_invalid(self):
        for dims in [(1,3),(4,0),(2.5,4)]:
            with self.assertRaises(ValueError):quadrant_boxes(*dims)
    def test_deterministic(self):self.assertEqual(quadrant_boxes(5598,6987),quadrant_boxes(5598,6987))
