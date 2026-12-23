import unittest
import numpy as np
from src.imaging.mask_support import source_coverage,partition_support,checked_box

class MaskSupportTests(unittest.TestCase):
    def test_two_masks_known_overlap(self):
        first=np.ones((2,3),bool);second=np.ones((2,3),bool);C=source_coverage([((0,0,3,2),first),((2,1,5,3),second)],(3,5))
        expected=np.array([[1,1,1,0,0],[1,1,2,1,1],[0,0,1,1,1]],np.uint16);np.testing.assert_array_equal(C,expected)
        U,A=partition_support(first,(0,0,3,2),C);self.assertEqual(int(U.sum()),5);self.assertEqual(int(A.sum()),1);self.assertTrue(A[1,2])

    def test_holes_not_rectangle_overlap(self):
        M=np.eye(3,dtype=bool);C=source_coverage([((0,0,3,3),M),((0,0,3,3),~M)],(3,3));self.assertTrue(np.all(C==1));U,A=partition_support(M,(0,0,3,3),C);np.testing.assert_array_equal(U,M);self.assertFalse(A.any())

    def test_max_count_does_not_wrap(self):
        C=source_coverage([((0,0,1,1),np.ones((1,1),bool))]*500,(1,1));self.assertEqual(C[0,0],500);U,A=partition_support(np.ones((1,1),bool),(0,0,1,1),C);self.assertFalse(U.any());self.assertTrue(A.all())

    def test_empty_local_mask_retained(self):
        C=source_coverage([((0,0,2,2),np.zeros((2,2),bool))],(2,2));U,A=partition_support(np.zeros((2,2),bool),(0,0,2,2),C);self.assertFalse((U|A).any())

    def test_inputs_not_mutated(self):
        M=np.ones((2,2),bool);old=M.copy();C=source_coverage([((0,0,2,2),M)],(2,2));saved=C.copy();partition_support(M,(0,0,2,2),C);np.testing.assert_array_equal(M,old);np.testing.assert_array_equal(C,saved)

    def test_bad_boxes(self):
        for b in ((-1,0,2,2),(0,0,3,2),(0,1,2,1),(0.,0,2,2),(True,0,2,2)):
            with self.assertRaises(ValueError):checked_box(b,(2,2))

    def test_bad_mask_literal(self):
        for mask in (np.ones((2,2),np.uint8)*255,np.ones((3,2),bool)):
            with self.assertRaises(ValueError):source_coverage([((0,0,2,2),mask)],(2,2))

    def test_inconsistent_or_unbounded_coverage(self):
        for C in (np.zeros((2,2),np.uint16),np.ones((2,2),np.uint8),np.full((2,2),501,np.uint16)):
            with self.assertRaises(ValueError):partition_support(np.ones((2,2),bool),(0,0,2,2),C)

    def test_bad_source_caps(self):
        for rows in ([],[((0,0,1,1),np.ones((1,1),bool))]*501):
            with self.assertRaises(ValueError):source_coverage(rows,(1,1))
        for shape in ((1,),(1,1,1),(0,1),(20001,1),(10001,10000),(1.0,1)):
            with self.assertRaises(ValueError):source_coverage([((0,0,1,1),np.ones((1,1),bool))],shape)

if __name__=='__main__':unittest.main()
