import unittest
import numpy as np
from PIL import Image
from tools.E442_image_frames import working_size,preprocess
class ImageFrameTests(unittest.TestCase):
    def test_fixed_aspect_dimensions(self):self.assertEqual(working_size([2412,2375]),(1536,1512));self.assertEqual(working_size([7925,7268]),(1536,1408))
    def test_no_upsampling(self):self.assertEqual(working_size([12,23]),(12,23));self.assertEqual(working_size([4000,1000]),(1536,384))
    def test_grayscale_axis_and_values(self):
        a=np.array([[[0,0,0],[255,255,255]],[[255,0,0],[0,255,0]]],dtype=np.uint8);result=preprocess(Image.fromarray(a));self.assertTrue(np.array_equal(result,[[0,255],[76,150]]))
    def test_invalid_dimensions_and_mode(self):
        for size,limit in [([True,23],1536),([0,23],1536),([12,23],0),([12],1536)]:
            with self.assertRaises(ValueError):working_size(size,limit)
        with self.assertRaises(ValueError):preprocess(Image.new('L',(2,2)))
if __name__=='__main__':unittest.main()
