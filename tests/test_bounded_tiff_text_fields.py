import unittest,struct
from src.imaging.bounded_tiff_text_fields import selected_text
def fixture(value=b'UV illumination\0',tag=270,kind=2,offset=38):
    return b'II'+struct.pack('<HIH',42,8,2)+struct.pack('<HHII',tag,kind,len(value),offset)+struct.pack('<HHII',273,4,1,38+len(value))+struct.pack('<I',0)+value
class Cases(unittest.TestCase):
    def test_literal(self):self.assertEqual(selected_text(fixture())['fields'][0]['text'],'UV illumination')
    def test_no_whitespace_rewrite(self):self.assertEqual(selected_text(fixture(b' A\nB \0'))['fields'][0]['text'],' A\nB ')
    def test_exact_hex_preserved(self):self.assertEqual(selected_text(fixture(b'abc\0\0'))['fields'][0]['exact_field_hex'],b'abc\0\0'.hex())
    def test_terminal_nuls(self):self.assertEqual(selected_text(fixture(b'abc\0\0'))['fields'][0]['terminal_NUL_bytes'],2)
    def test_XMP_opaque(self):self.assertEqual(selected_text(fixture(b'<!DOCTYPE fake>script()',700,1))['fields'][0]['text'],'<!DOCTYPE fake>script()')
    def test_unknown_tag_not_read(self):self.assertEqual(selected_text(fixture(tag=999))['fields'],[])
    def test_nontext_type_refused(self):self.assertEqual(selected_text(fixture(kind=7))['fields'][0]['status'],'REFUSED_TEXT_TYPE_OR_BOUND')
    def test_bad_UTF8_retained(self):self.assertEqual(selected_text(fixture(b'abc\xff\0'))['fields'][0]['status'],'REFUSED_NON_UTF8_LITERAL_RETAINED')
    def test_outside_saved_prefix(self):self.assertEqual(selected_text(fixture(offset=500))['fields'][0]['status'],'REFUSED_OUTSIDE_SAVED_METADATA_REGION')
    def test_pixel_region_refused(self):self.assertEqual(selected_text(fixture(offset=48))['fields'][0]['status'],'REFUSED_OUTSIDE_SAVED_METADATA_REGION')
if __name__=='__main__':unittest.main()
