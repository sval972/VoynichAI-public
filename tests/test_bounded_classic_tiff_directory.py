import unittest,struct
from src.imaging.bounded_classic_tiff_directory import inspect_prefix
def fixture(endian='<',entries=None,extra=b''):
    entries=entries or [(256,4,1,100),(257,4,1,200)];return (b'II' if endian=='<' else b'MM')+struct.pack(endian+'HIH',42,8,len(entries))+b''.join(struct.pack(endian+'HHII',*e) for e in entries)+struct.pack(endian+'I',0)+extra
class Cases(unittest.TestCase):
    def test_little(self):self.assertEqual(inspect_prefix(fixture())['fields']['width'],[100])
    def test_big(self):self.assertEqual(inspect_prefix(fixture('>'))['fields']['height'],[200])
    def test_short_inline(self):self.assertEqual(inspect_prefix(fixture(entries=[(258,3,1,16)]))['fields']['bits_per_sample'],[16])
    def test_short_vector(self):self.assertEqual(inspect_prefix(fixture(entries=[(258,3,3,26)],extra=struct.pack('<3H',8,8,8)))['fields']['bits_per_sample'],[8,8,8])
    def test_missing_vector(self):self.assertEqual(inspect_prefix(fixture(entries=[(258,3,3,10000)]))['status'],'NEEDS_MORE_METADATA_BYTES')
    def test_far_IFD(self):self.assertEqual(inspect_prefix(b'II'+struct.pack('<HI',42,1000))['status'],'NEEDS_MORE_METADATA_BYTES')
    def test_duplicate_tag(self):
        with self.assertRaises(ValueError):inspect_prefix(fixture(entries=[(256,4,1,1),(256,4,1,2)]))
    def test_bigtiff_refused(self):
        with self.assertRaises(ValueError):inspect_prefix(b'II'+struct.pack('<HI',43,8))
    def test_entry_cap(self):
        with self.assertRaises(ValueError):inspect_prefix(b'II'+struct.pack('<HIH',42,8,257))
    def test_huge_offset(self):self.assertEqual(inspect_prefix(fixture(entries=[(273,4,2,4294967295)]))['status'],'NEEDS_MORE_METADATA_BYTES')
    def test_value_cap(self):
        with self.assertRaises(ValueError):inspect_prefix(fixture(entries=[(258,3,4097,26)]))
    def test_truncated_next_pointer(self):self.assertEqual(inspect_prefix(fixture()[:-1])['status'],'NEEDS_MORE_METADATA_BYTES')
if __name__=='__main__':unittest.main()
