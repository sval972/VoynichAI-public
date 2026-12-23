import unittest
import numpy as np
from src.imaging.horizontal_run_diagnostic import exact_zero_edge_component,longest_horizontal_run,diagnose


class RunTests(unittest.TestCase):
    def test_run_endpoints(self):
        a=np.zeros((3,8),bool);a[1,2:7]=True
        self.assertEqual(longest_horizontal_run(a),dict(length=5,row=1,start=2,end_exclusive=7))

    def test_tie_first_row_column(self):
        a=np.zeros((2,8),bool);a[0,4:7]=True;a[1,0:3]=True
        self.assertEqual(longest_horizontal_run(a)['row'],0)

    def test_empty_ink(self):
        self.assertEqual(longest_horizontal_run(np.zeros((2,8),bool))['length'],0)

    def test_entire_row(self):
        self.assertEqual(longest_horizontal_run(np.ones((1,8),bool))['end_exclusive'],8)

    def test_isolated_zero_retained(self):
        a=np.full((5,5,3),255,np.uint8);a[2,2]=0
        self.assertFalse(exact_zero_edge_component(a).any())

    def test_edge_zero_excluded(self):
        a=np.full((5,5,3),255,np.uint8);a[0,1]=0;a[1,1]=0
        self.assertEqual(int(exact_zero_edge_component(a).sum()),2)

    def test_four_connectivity_not_diagonal(self):
        a=np.full((5,5,3),255,np.uint8);a[0,0]=0;a[1,1]=0
        self.assertEqual(int(exact_zero_edge_component(a).sum()),1)

    def test_near_zero_not_exact_zero(self):
        a=np.full((3,3,3),255,np.uint8);a[0,0]=1
        self.assertFalse(exact_zero_edge_component(a).any())

    def test_artificial_exterior_dominates(self):
        a=np.full((8,20,3),255,np.uint8);a[0,:]=0;a[4,5:12]=30
        r,_=diagnose(a,[128]);self.assertEqual(r['threshold_rows'][0]['raw_longest_run']['length'],20);self.assertEqual(r['threshold_rows'][0]['conditional_longest_run']['length'],7)

    def test_legitimate_ink_at_edge_also_lost(self):
        # Ground-truth synthetic writing stroke; the pixel rule cannot know its role.
        a=np.full((8,20,3),255,np.uint8);a[4,0:12]=0
        r,_=diagnose(a,[128]);self.assertEqual(r['threshold_rows'][0]['conditional_longest_run']['length'],0)

    def test_literal_luminance_boundary(self):
        a=np.full((3,4,3),129,np.uint8);r,_=diagnose(a,[128,129]);self.assertEqual([z['dark_pixels'] for z in r['threshold_rows']],[0,12])

    def test_invalid_planes(self):
        with self.assertRaises(ValueError):exact_zero_edge_component(np.zeros((3,3),np.uint8))
        with self.assertRaises(ValueError):longest_horizontal_run(np.zeros((3,3),np.uint8))
