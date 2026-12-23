from pathlib import Path
from unittest.mock import patch
import unittest,tempfile
from src.imaging.fixed_base_tiff import classify,inspect,crop_frame_zero
from tools.E546_manual_tiff_fixture import make


def frame(w,h,index=0,flag=0,orientation=1):return dict(frame=index,width=w,height=h,mode='L',bits=[8],orientation=orientation,subfile_type=flag,subifds=[])


class FixedBaseTests(unittest.TestCase):
    def test_single(self):self.assertEqual(classify([frame(4,4)],4,4)['selected_frame'],0)
    def test_pyramid(self):self.assertEqual(classify([frame(4,4),frame(2,2,1,1),frame(1,1,2,1)],4,4)['selected_frame'],0)
    def test_repeated(self):self.assertIsNone(classify([frame(4,4),frame(4,4,1,1)],4,4)['selected_frame'])
    def test_nonhalving(self):self.assertIsNone(classify([frame(8,8),frame(3,3,1,1)],8,8)['selected_frame'])
    def test_orientation(self):self.assertIsNone(classify([frame(4,4),frame(2,2,1,1,3)],4,4)['selected_frame'])
    def test_mode_bits(self):
        row=frame(4,4);row['bits']=[16];self.assertIsNone(classify([row],4,4)['selected_frame'])
    def test_wrong_base(self):self.assertIsNone(classify([frame(4,4)],3,4)['selected_frame'])
    def test_missing_flags(self):self.assertEqual(classify([frame(4,4,flag=None),frame(2,2,1,None)],4,4)['missing_reduced_flags'],[1])
    def test_page_flag(self):self.assertIsNone(classify([frame(4,4),frame(2,2,1,3)],4,4)['selected_frame'])
    def test_count(self):self.assertEqual(classify([frame(4,4)]*33,4,4)['status'],'REFUSED_FRAME_COUNT')
    def test_manual_headers_no_pixel_load(self):
        root=Path('cache/E546_fixtures');root.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as folder:
            assert Path(folder).resolve().is_relative_to(Path.cwd().resolve());path=Path(folder)/'pyramid.tif';path.write_bytes(make([dict(width=4,height=4,orientation=1,subfile_type=0),dict(width=2,height=2,orientation=1,subfile_type=1)]))
            with patch('PIL.TiffImagePlugin.TiffImageFile.load',side_effect=AssertionError('No pixel load')):result=inspect(path,4,4)
            self.assertEqual(result['selected_frame'],0);self.assertEqual(len(result['frames']),2)
    def test_only_base_pixels(self):
        root=Path('cache/E546_fixtures');root.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=root) as folder:
            assert Path(folder).resolve().is_relative_to(Path.cwd().resolve());path=Path(folder)/'pyramid.tif';path.write_bytes(make([dict(width=4,height=4,orientation=1,subfile_type=0),dict(width=2,height=2,orientation=1,subfile_type=1,pixels=b'\xff'*4)]));image,trace=crop_frame_zero(path,4,4,[1,1,3,3]);self.assertEqual(list(image.getdata()),[5,6,9,10]);self.assertFalse(trace['other_main_IFD_pixels_loaded'])


if __name__=='__main__':unittest.main()
