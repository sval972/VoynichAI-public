import unittest
import numpy as np
from PIL import Image
from tools.E447_reference_frames import regional_plan,preprocess

CSV='paragraph,origin_x,origin_y,scale,offset_dx,offset_dy,role\n1,10,20,2,0,0,x\n'
class ReferenceFrameTests(unittest.TestCase):
    def test_nominal_box(self):
        p=regional_plan(CSV,[['1','0','0'],['0','1','0']],(20,10),(100,100),3)
        self.assertEqual(p['box'],[7,17,23,28]);self.assertEqual(p['size'],[16,11])
    def test_unclipped_rejection(self):
        with self.assertRaises(ValueError):regional_plan(CSV,[['1','0','0'],['0','1','0']],(20,10),(100,100),30)
    def test_center_edge_conversion(self):
        p=regional_plan(CSV,[['2','0','5'],['0','2','7']],(20,10),(100,100),0)
        self.assertEqual(p['box'],[24,46,45,57])
    def test_inverse_grayscale(self):
        a=np.array([[[0,0,0],[255,255,255]],[[100,100,100],[128,128,128]]],dtype=np.uint8)
        np.testing.assert_array_equal(preprocess(Image.fromarray(a),inverted=True),[[255,0],[155,127]])
    def test_size_and_badmode(self):
        im=Image.new('RGB',(3600,3551));self.assertEqual(preprocess(im).shape,(1515,1536))
        with self.assertRaises(ValueError):preprocess(Image.new('L',(10,10)))

if __name__=='__main__':unittest.main()
