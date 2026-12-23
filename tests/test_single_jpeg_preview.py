from pathlib import Path
import tempfile,unittest,hashlib
from PIL import Image,UnidentifiedImageError
from src.imaging.single_jpeg_preview import prepare
class Cases(unittest.TestCase):
    def setUp(self):
        root=Path('cache/E591_header_tests');root.mkdir(parents=True,exist_ok=True);self.tmp=tempfile.TemporaryDirectory(dir=root);self.path=Path(self.tmp.name)/'image.jpg'
    def tearDown(self):self.tmp.cleanup()
    def make(self,mode='RGB',format='JPEG',orientation=None):
        image=Image.new(mode,(20,30));kw={}
        if orientation is not None:exif=image.getexif();exif[274]=orientation;kw['exif']=exif
        image.save(self.path,format=format,**kw);image.close()
    def test_plain_jpeg_optional_frame_attribute(self):
        self.make();m,views=prepare(self.path,(20,30));self.assertTrue(m['admitted']);self.assertEqual(m['frames'],1)
        for v in views:v['image'].close()
    def test_png_suffix_does_not_admit_nonjpeg(self):self.make(format='PNG');self.assertFalse(prepare(self.path,(20,30))[0]['admitted'])
    def test_grayscale_not_silently_normalized(self):self.make(mode='L');self.assertFalse(prepare(self.path,(20,30))[0]['admitted'])
    def test_wrong_dimensions_refused(self):self.make();self.assertFalse(prepare(self.path,(30,20))[0]['admitted'])
    def test_rotation_not_silently_transposed(self):self.make(orientation=6);self.assertFalse(prepare(self.path,(20,30))[0]['admitted'])
    def test_raw_bytes_preserved_and_fixed_rectangles(self):
        self.make();before=self.path.read_bytes();m,views=prepare(self.path,(20,30));self.assertEqual(self.path.read_bytes(),before);self.assertEqual([v['rectangle'] for v in views],[[0,0,20,30],[4,6,16,24]])
        for v in views:v['image'].close()
    def test_corrupt_bytes_not_admitted(self):
        self.path.write_bytes(b'not a jpeg')
        with self.assertRaises(UnidentifiedImageError):prepare(self.path,(20,30))
if __name__=='__main__':unittest.main()
