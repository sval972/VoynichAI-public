import unittest
from src.corpus.pdf_table_locator import compose,point,pixel_origin,decode_label,cell_at,IDENTITY
class Tests(unittest.TestCase):
    def test_identity(self):self.assertEqual(compose(IDENTITY,IDENTITY),list(IDENTITY))
    def test_form_translation(self):self.assertEqual(point(compose([1,0,0,1,0.001,5.67],IDENTITY),0,0),[.001,5.67])
    def test_scale_then_translation(self):self.assertEqual(point(compose([2,0,0,3,7,11],[1,0,0,1,5,9]),1,2),[19,44])
    def test_order_not_commutative(self):self.assertNotEqual(compose([2,0,0,2,0,0],[1,0,0,1,3,4]),compose([1,0,0,1,3,4],[2,0,0,2,0,0]))
    def test_nested_form(self):self.assertEqual(point(compose([1,0,0,1,2,3],compose([0,1,-1,0,0,0],[2,0,0,2,0,0])),4,5),[-8,11])
    def test_pixel_vertical_inversion(self):self.assertEqual(pixel_origin(IDENTITY,IDENTITY,[1,0,0,1,72,720]),[160.,160.])
    def test_outer_shift(self):self.assertAlmostEqual(pixel_origin([1,0,0,1,0,5.67],IDENTITY,[1,0,0,1,72,720])[1],147.4)
    def test_ascii_two_bytes_not_utf16(self):self.assertEqual(decode_label(b'ah',{i:chr(i) for i in range(256)},{}),'ah')
    def test_font_map(self):self.assertEqual(decode_label(b'\xc4',{196:'Ä'},{}),'Ä')
    def test_tounicode_override(self):self.assertEqual(decode_label(b'a',{97:'a'},{'a':'x'}),'x')
    def test_identity_font_map(self):self.assertEqual(decode_label(bytes.fromhex('00690003'),'utf-16-be',{'i':'α','\x03':' '}),'α ')
    def test_incomplete_cid(self):
        with self.assertRaises(ValueError):decode_label(b'\x00','utf-16-be',{})
    def test_unmapped_cid(self):
        with self.assertRaises(ValueError):decode_label(b'\x00a','utf-16-be',{})
    def test_missing_byte(self):
        with self.assertRaises(ValueError):decode_label(b'b',{97:'a'}, {})
    def test_no_implicit_encoding(self):
        with self.assertRaises(ValueError):decode_label(b'ah','charmap',{})
    def test_cells_half_open(self):self.assertEqual(cell_at(10,15,[0,10,20],[0,10,20]),(1,1))
    def test_outside(self):self.assertIsNone(cell_at(20,15,[0,10,20],[0,10,20]))
if __name__=='__main__':unittest.main()
