import unittest
import cv2,numpy as np
from PIL import Image
from tools.E449_processed_reference_frames import preprocess
from src.imaging.documented_uv_style import plate,jpeg85
class ProcessedFramesTests(unittest.TestCase):
    def test_source_unmodified_grayscale(self):
        a=np.arange(12,dtype=np.uint8).reshape(2,2,3);im=Image.fromarray(a)
        np.testing.assert_array_equal(preprocess(im),np.asarray(im.convert('L')))
    def test_target_uniform(self):
        np.testing.assert_array_equal(preprocess(Image.new('RGB',(64,64),'white'),reference=False),np.full((64,64),18,dtype=np.uint8))
    def test_RGB_BGR_equivalence(self):
        a=np.random.Generator(np.random.PCG64(449001)).integers(0,256,(32,32,3),dtype=np.uint8)
        np.testing.assert_array_equal(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY),cv2.cvtColor(a[:,:,::-1],cv2.COLOR_BGR2GRAY))
        expected=jpeg85(plate(cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)))[0]
        np.testing.assert_array_equal(preprocess(Image.fromarray(a),reference=False),expected)
    def test_resizing_stage(self):
        im=Image.new('RGB',(100,80),(30,60,90));self.assertEqual(preprocess(im,50,False).shape,(40,50))
    def test_badmode(self):
        with self.assertRaises(ValueError):preprocess(Image.new('L',(10,10)))
if __name__=='__main__':unittest.main()
