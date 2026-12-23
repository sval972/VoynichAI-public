from pathlib import Path
from unittest.mock import patch
import tempfile,unittest,struct
from PIL import Image,TiffImagePlugin
from src.imaging.exact_tiff_crop import crop_tiff,context_box,validate_box,save_verified_png


class ExactTiffCropTests(unittest.TestCase):
    def setUp(self):
        root=Path('cache/E544_fixtures');root.mkdir(parents=True,exist_ok=True);self.tmp=tempfile.TemporaryDirectory(dir=root);self.root=Path(self.tmp.name)
    def tearDown(self):
        assert self.root.resolve().is_relative_to(Path.cwd().resolve());self.tmp.cleanup()
    def source(self,mode='L',orientation=None):
        im=Image.new(mode,(4,3));im.putdata(list(range(12)) if mode=='L' else [(i,i+20,i+40) for i in range(12)]);path=self.root/'source.tif';kw={}
        if orientation is not None:tag=TiffImagePlugin.ImageFileDirectory_v2();tag[274]=orientation;kw['tiffinfo']=tag
        im.save(path,format='TIFF',**kw);return path
    def test_l_exact(self):
        im,t=crop_tiff(self.source(),4,3,[1,1,3,3]);self.assertEqual(list(im.getdata()),[5,6,9,10]);self.assertTrue(t['pixels_loaded'])
    def test_rgb_exact(self):
        im,t=crop_tiff(self.source('RGB'),4,3,[0,0,2,2]);self.assertEqual(list(im.getdata()),[(0,20,40),(1,21,41),(4,24,44),(5,25,45)])
    def test_full(self):self.assertEqual(list(crop_tiff(self.source(),4,3,[0,0,4,3])[0].getdata()),list(range(12)))
    def test_bad_box(self):
        for b in [[-1,0,2,2],[0,0,5,2],[2,0,1,2],[0,0,0,2],[0,0,True,2],[0,0,1.0,2]]:
            with self.assertRaises(ValueError):validate_box(b,4,3)
    def test_context(self):self.assertEqual(context_box([1131,1651,1235,1724],2972,3766),(923,1578,1443,1797))
    def test_context_refuse_no_clip(self):
        with self.assertRaises(ValueError):context_box([0,0,2,2],4,3)
    def test_wrong_size_no_load(self):
        path=self.source()
        with patch('PIL.TiffImagePlugin.TiffImageFile.load',side_effect=AssertionError('No load')):im,t=crop_tiff(path,3,4,[0,0,2,2])
        self.assertIsNone(im);self.assertFalse(t['pixels_loaded'])
    def test_rotation_no_load(self):
        path=self.source(orientation=6)
        with patch('PIL.TiffImagePlugin.TiffImageFile.load',side_effect=AssertionError('No load')):im,t=crop_tiff(path,4,3,[0,0,2,2])
        self.assertIsNone(im);self.assertFalse(t['pixels_loaded'])
    def test_pixel_cap(self):
        path=self.source()
        with patch('PIL.TiffImagePlugin.TiffImageFile.load',side_effect=AssertionError('No load')):im,t=crop_tiff(path,4,3,[0,0,2,2],10)
        self.assertEqual(t['status'],'REFUSED_PIXEL_BOUND_BEFORE_LOAD')
    def test_png_roundtrip(self):
        im,_=crop_tiff(self.source('RGB'),4,3,[1,1,3,3]);r=save_verified_png(im,self.root/'crop.png');self.assertTrue(r['lossless_roundtrip_checked'])
    def test_no_overwrite(self):
        im,_=crop_tiff(self.source(),4,3,[0,0,1,1]);path=self.root/'crop.png';save_verified_png(im,path);old=path.read_bytes()
        with self.assertRaises(FileExistsError):save_verified_png(im,path)
        self.assertEqual(path.read_bytes(),old)
    def test_manual_ifd_pixels(self):
        tags=[(256,4,2),(257,4,3),(258,3,8),(259,3,1),(262,3,1),(273,4,146),(274,3,1),(277,3,1),(278,4,3),(279,4,6),(284,3,1)];raw=b'II'+struct.pack('<HIH',42,8,len(tags))
        for tag,kind,value in tags:raw+=struct.pack('<HHI',tag,kind,1)+(struct.pack('<I',value) if kind==4 else struct.pack('<HH',value,0))
        raw+=struct.pack('<I',0)+bytes(range(6));path=self.root/'manual.tif';path.write_bytes(raw);im,t=crop_tiff(path,2,3,[1,1,2,3]);self.assertEqual(list(im.getdata()),[3,5])


if __name__=='__main__':unittest.main()
