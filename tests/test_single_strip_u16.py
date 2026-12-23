from pathlib import Path
import unittest,uuid
import numpy as np
from PIL import Image,TiffImagePlugin
from src.imaging.single_strip_u16 import decode,layout,contrast,working
class Cases(unittest.TestCase):
    def setUp(self):self.root=Path('cache/E563_u16_fixtures')/str(uuid.uuid4());self.root.mkdir(parents=True)
    def image(self,a,big=False,extra=None):
        p=self.root/'source.tif';info=TiffImagePlugin.ImageFileDirectory_v2();info[274]=1;info[277]=1
        if extra:
            for k,v in extra.items():info[k]=v
        Image.fromarray(a.astype('>u2' if big else '<u2')).save(p,compression='raw',tiffinfo=info);return p
    def test_little_endian_values(self):
        a=np.array([[0,1,255],[256,32768,65535]],np.uint16);b,m=decode(self.image(a));self.assertTrue(np.array_equal(a,b));self.assertEqual(m['byte_order'],'little')
    def test_big_endian_values(self):
        a=np.array([[2,513],[32769,65534]],np.uint16);b,m=decode(self.image(a,True));self.assertTrue(np.array_equal(a,b));self.assertEqual(m['byte_order'],'big')
    def test_standard_default_disclosed(self):self.assertIn('DEFAULT',decode(self.image(np.arange(9,dtype=np.uint16).reshape(3,3)))[1]['sample_format_basis'])
    def test_orientation_refuses(self):
        with self.assertRaises(ValueError):decode(self.image(np.arange(9,dtype=np.uint16).reshape(3,3),extra={274:3}))
    def test_extra_bytes_refuse(self):
        p=self.image(np.arange(9,dtype=np.uint16).reshape(3,3));p.write_bytes(p.read_bytes()+b'junk')
        with self.assertRaises(ValueError):decode(p)
    def test_truncated_refuses(self):
        p=self.image(np.arange(9,dtype=np.uint16).reshape(3,3));p.write_bytes(p.read_bytes()[:-1])
        with self.assertRaises(ValueError):decode(p)
    def test_tone_scalar_oracle(self):
        a=np.arange(203,dtype=np.uint16).reshape(7,29)*211;b,t=contrast(a);values=sorted(int(v) for row in a for v in row);lo=values[(len(values)-1)//100];hi=values[((len(values)-1)*99+99)//100];expected=[[max(0,min(hi-lo,int(v)-lo))*255//(hi-lo) for v in row] for row in a];self.assertTrue(np.array_equal(b,expected));self.assertEqual(t['low_value'],lo)
    def test_extremes_monotone(self):
        a=np.array([[0,1,257,32768,65534,65535]],np.uint16);b,t=contrast(a);self.assertEqual(int(b[0,0]),0);self.assertEqual(int(b[0,-1]),255);self.assertTrue(np.all(np.diff(b.astype(np.int16))>=0))
    def test_flat_refused(self):
        with self.assertRaises(ValueError):contrast(np.full((4,4),100,np.uint16))
    def test_no_upsample(self):self.assertEqual(working(np.arange(48,dtype=np.uint16).reshape(6,8))[0].shape,(6,8))
    def test_fixed_downsize(self):self.assertEqual(working(np.arange(1200,dtype=np.uint16).reshape(30,40),20)[0].shape,(15,20))
    def test_wrong_dtype_refused(self):
        with self.assertRaises(ValueError):contrast(np.zeros((4,4),np.uint8))
if __name__=='__main__':unittest.main()
