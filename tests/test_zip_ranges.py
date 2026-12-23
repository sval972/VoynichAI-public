import unittest,io,zipfile,struct
from src.corpus.zip_ranges import directory,local_header,member
class ZipRangesTests(unittest.TestCase):
 def sample(self,method=zipfile.ZIP_DEFLATED,name='data/a.xml'):
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w',compression=method) as z:z.writestr(name,b'<a>known</a>')
  data=b.getvalue();start=data.index(b'PK\x01\x02');r=directory(data[start:],start,len(data))['entries'][0];return data,r
 def test_deflated(self):
  d,r=self.sample();n,e=local_header(d[:30],r);self.assertEqual(member(d[:30],d[30:30+n+e+r['compressed_bytes']],r),b'<a>known</a>')
 def test_stored(self):
  d,r=self.sample(zipfile.ZIP_STORED);n,e=local_header(d[:30],r);self.assertEqual(member(d[:30],d[30:30+n+e+r['compressed_bytes']],r),b'<a>known</a>')
 def test_crc_reject(self):
  d,r=self.sample(zipfile.ZIP_STORED);n,e=local_header(d[:30],r);body=bytearray(d[30:30+n+e+r['compressed_bytes']]);body[-1]^=1
  with self.assertRaises(AssertionError):member(d[:30],bytes(body),r)
 def test_traversal(self):
  with self.assertRaises(AssertionError):self.sample(name='../a.xml')
 def test_truncated_directory(self):
  d,r=self.sample()
  with self.assertRaises(AssertionError):directory(d[:-1],0,len(d))
 def test_wrong_local_identity(self):
  d,r=self.sample();r['method']=0
  with self.assertRaises(AssertionError):local_header(d[:30],r)
