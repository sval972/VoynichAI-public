import unittest
import numpy as np
from src.imaging.oriented_sampling import sample_oriented

class OrientedSamplingTests(unittest.TestCase):
    def setUp(self):
        y,x = np.indices((20,20))
        self.image = np.stack([x,y,x+y],axis=2).astype(np.uint8)
    def test_identity(self):
        r=sample_oriented(self.image,[2,3],[1,0],[0,1],[4,5])
        np.testing.assert_array_equal(r['rgb_float64'],self.image[3:8,2:6])
    def test_affine_interpolation(self):
        r=sample_oriented(self.image,[8,4],[.6,.8],[-.8,.6],[4,3])
        q=r['source_edge_coordinates']-.5
        np.testing.assert_allclose(r['rgb_float64'],np.stack([q[...,0],q[...,1],q.sum(axis=2)],axis=2),atol=1e-12)
    def test_quarter_turn(self):
        r=sample_oriented(self.image,[10,3],[0,1],[-1,0],[4,3])
        for i in range(3):
            for j in range(4):
                np.testing.assert_array_equal(r['rgb_float64'][i,j],self.image[3+j,9-i])
    def test_reverse(self):
        r=sample_oriented(self.image,[10,10],[-1,0],[0,-1],[4,3])
        np.testing.assert_array_equal(r['rgb_float64'],self.image[7:10,6:10][::-1,::-1])
    def test_exact_last_center(self):
        r=sample_oriented(self.image,[19,19],[1,0],[0,1],[1,1])
        np.testing.assert_array_equal(r['rgb_float64'][0,0],self.image[19,19])
    def test_no_border_fill(self):
        with self.assertRaises(ValueError):
            sample_oriented(self.image,[-.1,0],[1,0],[0,1],[1,1])
    def test_bad_axes(self):
        for a,n in [([1,0],[1,0]),([2,0],[0,1]),([float('nan'),0],[0,1])]:
            with self.assertRaises(ValueError):
                sample_oriented(self.image,[2,2],a,n,[3,3])
    def test_bad_image_or_size(self):
        for image,size in [(self.image.astype(float),[2,2]),(self.image,[True,2]),(self.image,[0,2])]:
            with self.assertRaises(ValueError):
                sample_oriented(image,[2,2],[1,0],[0,1],size)

if __name__=='__main__': unittest.main()
