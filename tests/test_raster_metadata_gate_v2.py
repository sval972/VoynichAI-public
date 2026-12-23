from pathlib import Path
import tempfile,unittest,struct
from unittest.mock import patch
from PIL import Image,TiffImagePlugin
from src.imaging.raster_metadata_gate_v2 import select_member,inspect_tiff_header


class RasterMetadataGateTests(unittest.TestCase):
    def setUp(self):
        root=Path('cache/E539_synthetic_metadata');root.mkdir(parents=True,exist_ok=True);self.tmp=tempfile.TemporaryDirectory(dir=root);self.root=Path(self.tmp.name);self.source='jp2/admin-upload/f/example.tif'
    def tearDown(self):self.tmp.cleanup()
    def row(self,name,kind='REGULAR',size=20):return dict(name=name,kind=kind,size=size)
    def save(self,mode='L',size=(4,3),orientation=None,frames=False,fmt='TIFF'):
        path=self.root/'image.bin';im=Image.new(mode,size);kw={}
        if orientation is not None:tags=TiffImagePlugin.ImageFileDirectory_v2();tags[274]=orientation;kw['tiffinfo']=tags
        if frames:kw.update(save_all=True,append_images=[Image.new(mode,size)])
        im.save(path,format=fmt,**kw);return path
    def test_exact_routes(self):
        for prefix in ['', 'images/', 'digipal_project/', 'digipal_project/images/', './images/']:
            self.assertEqual(select_member([self.row(prefix+self.source)],self.source)['status'],'EXACT_DECLARED_ROUTE_CANDIDATE')
    def test_basename_not_accepted(self):self.assertEqual(select_member([self.row('other/example.tif')],self.source)['status'],'REFUSED_NO_EXACT_ROUTE')
    def test_ambiguous_routes(self):self.assertEqual(select_member([self.row(self.source),self.row('images/'+self.source)],self.source)['status'],'REFUSED_MULTIPLE_EXACT_ROUTES')
    def test_duplicate(self):
        with self.assertRaises(ValueError):select_member([self.row(self.source),self.row('./'+self.source)],self.source)
    def test_unsafe(self):
        for name,kind in [('../bad','REGULAR'),('/bad','REGULAR'),('bad\\x','REGULAR'),('x','SYMLINK')]:
            with self.assertRaises(ValueError):select_member([self.row(name,kind)],self.source)
    def test_size_cap(self):
        with self.assertRaises(ValueError):select_member([self.row(self.source,size=99)],self.source,20)
    def test_source_path_literal(self):
        for path in ['foo/example.tif','jp2/admin-upload/../x','jp2/admin-upload//f/x']:
            with self.assertRaises(ValueError):select_member([],path)
    def test_l_header(self):self.assertEqual(inspect_tiff_header(self.save(),4,3)['status'],'METADATA_MATCH_CANDIDATE_FRAME_UNVERIFIED')
    def test_rgb_header(self):self.assertEqual(inspect_tiff_header(self.save('RGB'),4,3)['status'],'METADATA_MATCH_CANDIDATE_FRAME_UNVERIFIED')
    def test_missing_orientation_preserved(self):self.assertTrue(inspect_tiff_header(self.save(),4,3)['missing_orientation_preserved'])
    def test_explicit_orientation(self):self.assertEqual(inspect_tiff_header(self.save(orientation=1),4,3)['orientation_tag'],1)
    def test_orientation_transform_refused(self):
        for orientation in range(2,9):self.assertEqual(inspect_tiff_header(self.save(orientation=orientation),4,3)['status'],'REFUSED_ORIENTATION_TRANSFORM')
    def test_oriented_dimensions_separate(self):
        r=inspect_tiff_header(self.save(orientation=6),4,3)
        self.assertEqual((r['width'],r['height']),(4,3));self.assertEqual((r['reported_width'],r['reported_height']),(3,4));self.assertEqual(r['status'],'REFUSED_ORIENTATION_TRANSFORM')
    def test_mismatch(self):self.assertEqual(inspect_tiff_header(self.save(),3,4)['status'],'REFUSED_DIMENSION_MISMATCH')
    def test_multiframe(self):self.assertEqual(inspect_tiff_header(self.save(frames=True),4,3)['status'],'REFUSED_MULTIFRAME')
    def test_other_format(self):self.assertEqual(inspect_tiff_header(self.save(fmt='PNG'),4,3)['status'],'REFUSED_NOT_TIFF')
    def test_mode_refused(self):self.assertEqual(inspect_tiff_header(self.save('1'),4,3)['status'],'REFUSED_UNQUALIFIED_MODE')
    def test_invalid_expected(self):
        with self.assertRaises(ValueError):inspect_tiff_header(self.save(),True,3)
    def test_no_pixel_load(self):
        path=self.save()
        with patch('PIL.TiffImagePlugin.TiffImageFile.load',side_effect=AssertionError('Pixel decode forbidden')):self.assertFalse(inspect_tiff_header(path,4,3)['pixels_loaded'])
    def test_manual_little_endian_ifd(self):
        # Literal classic-TIFF IFD entries, independent of Pillow's encoder.
        tags=[(256,4,2),(257,4,3),(258,3,8),(259,3,1),(262,3,1),(273,4,146),(274,3,1),(277,3,1),(278,4,3),(279,4,6),(284,3,1)]
        raw=b'II'+struct.pack('<HIH',42,8,len(tags))
        for tag,kind,value in tags:raw+=struct.pack('<HHI',tag,kind,1)+(struct.pack('<I',value) if kind==4 else struct.pack('<HH',value,0))
        raw+=struct.pack('<I',0)+bytes(range(6));path=self.root/'manual.tif';path.write_bytes(raw);self.assertEqual(len(raw),152)
        with patch('PIL.TiffImagePlugin.TiffImageFile.load',side_effect=AssertionError('Pixel decode forbidden')):
            r=inspect_tiff_header(path,2,3)
        self.assertEqual(r['status'],'METADATA_MATCH_CANDIDATE_FRAME_UNVERIFIED');self.assertEqual(r['orientation_tag'],1)


if __name__=='__main__':unittest.main()
