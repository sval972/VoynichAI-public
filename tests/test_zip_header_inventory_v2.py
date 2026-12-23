import io,unittest,zipfile,stat
from src.corpus.zip_header_inventory_v2 import inventory_headers,select_documents
class HeaderOnly:
    def __init__(self,infos):self.infos=infos
    def infolist(self):return self.infos
    def read(self,*args):raise AssertionError('No member contents')
def info(name,size=0,compressed=0):
    i=zipfile.ZipInfo(name);i.file_size=size;i.compress_size=compressed;i.header_offset=0;i.CRC=0;return i
class TestZipHeaderInventory(unittest.TestCase):
    def test_header_only(self):self.assertEqual(inventory_headers(HeaderOnly([info('README.md')]))[0]['path'],'README.md')
    def test_unsafe_paths(self):
        for name in ['/a','../a','a/../b','./a','a//b','a\\b','C:a','']:
            with self.subTest(name=name),self.assertRaises(ValueError):inventory_headers(HeaderOnly([info(name)]))
    def test_duplicate_casefold(self):
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([info('A'),info('a')]))
    def test_symlink(self):
        i=info('a');i.external_attr=(stat.S_IFLNK|0o777)<<16
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))
    def test_encryption(self):
        i=info('a');i.flag_bits=1
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))
    def test_compression(self):
        i=info('a');i.compress_type=zipfile.ZIP_LZMA
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))
    def test_size_and_ratio(self):
        for size,compressed in [(33554433,33554433),(1001,1)]:
            with self.assertRaises(ValueError):inventory_headers(HeaderOnly([info('a',size,compressed)]))
        self.assertEqual(inventory_headers(HeaderOnly([info('a',1000,1)]))[0]['uncompressed_size'],1000)
    def test_count(self):
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([info(str(i)) for i in range(1001)]))
    def test_total_bound(self):
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([info(str(i),33554432,33554432) for i in range(9)]))
    def test_selection_is_not_content(self):
        rows=inventory_headers(HeaderOnly([info('z/README.md'),info('README.txt'),info('LICENSE'),info('validation/CRITERIA.md'),info('validation/a.csv'),info('code/a.py')]))
        self.assertEqual([r['path'] for r in select_documents(rows)],['README.txt','LICENSE','validation/CRITERIA.md'])
    def test_absent_docs_no_substitute(self):self.assertEqual(select_documents(inventory_headers(HeaderOnly([info('data/words.csv')]))),[])
    def test_real_zip_no_member_read(self):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:z.writestr('README.md','not read')
        with zipfile.ZipFile(io.BytesIO(b.getvalue())) as z:
            z.open=lambda *args,**kwargs:(_ for _ in ()).throw(AssertionError('forbidden'))
            self.assertEqual(len(inventory_headers(z)),1)

    def test_raw_name_nul_not_silently_truncated(self):
        i=info("safe"+chr(0)+"hidden")
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))
    def test_raw_backslash_not_normalized(self):
        i=info("a"+chr(92)+"b")
        with self.assertRaises(ValueError):inventory_headers(HeaderOnly([i]))
