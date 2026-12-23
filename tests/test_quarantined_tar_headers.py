import unittest,tarfile,io,hashlib
from src.corpus.quarantined_tar_headers import inspect_tar

def archive(items,fmt=tarfile.USTAR_FORMAT):
 b=io.BytesIO()
 with tarfile.open(fileobj=b,mode='w',format=fmt) as t:
  for name,value,kind in items:
   q=tarfile.TarInfo(name);q.type=kind;q.size=len(value) if kind==tarfile.REGTYPE else 0;q.mtime=123;q.mode=0o644;t.addfile(q,io.BytesIO(value) if q.size else None)
 return b.getvalue()
class Fixtures(unittest.TestCase):
 def test_regular(self):
  r=inspect_tar(archive([('udhr-abc.txt',b'opaque',tarfile.REGTYPE)]));self.assertEqual(r[0]['size'],6);self.assertEqual(r[0]['payload_sha256'],hashlib.sha256(b'opaque').hexdigest());self.assertEqual(r[0]['payload_offset'],512)
 def test_directory(self):
  r=inspect_tar(archive([('folder',b'',tarfile.DIRTYPE),('folder/a',b'x',tarfile.REGTYPE)]));self.assertEqual([z['type'] for z in r],['directory','regular']);self.assertEqual(r[1]['header_offset'],512)
 def test_order_duplicates(self):
  r=inspect_tar(archive([('b',b'x',tarfile.REGTYPE),('a',b'x',tarfile.REGTYPE)]));self.assertEqual([z['name'] for z in r],['b','a']);self.assertEqual(r[0]['payload_sha256'],r[1]['payload_sha256'])
 def test_prefix(self):
  name='longdirectory'*7+'/udhr-abc_variant.txt';r=inspect_tar(archive([(name,b'x',tarfile.REGTYPE)]));self.assertEqual(r[0]['name'],name)
 def test_tarfile_match(self):
  data=archive([('directory',b'',tarfile.DIRTYPE),('a',b'a'*777,tarfile.REGTYPE),('b',b'',tarfile.REGTYPE)]);ours=inspect_tar(data)
  with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as t:
   ref=t.getmembers();self.assertEqual([(z['name'],z['size'],z['header_offset'],z['payload_offset'],z['mtime'],z['mode']) for z in ours],[(q.name,q.size,q.offset,q.offset_data,q.mtime,q.mode) for q in ref])
 def test_empty_archive(self):self.assertEqual(inspect_tar(archive([])),[])
 def test_checksum(self):
  a=bytearray(archive([('a',b'x',tarfile.REGTYPE)]));a[0]^=1
  with self.assertRaises(ValueError):inspect_tar(bytes(a))
 def test_unaligned(self):
  with self.assertRaises(ValueError):inspect_tar(archive([('a',b'x',tarfile.REGTYPE)])[:700])
 def test_missing_terminators(self):
  with self.assertRaises(ValueError):inspect_tar(archive([('a',b'x',tarfile.REGTYPE)])[:1024])
 def test_no_symlink(self):
  with self.assertRaises(ValueError):inspect_tar(archive([('link',b'',tarfile.SYMTYPE)]))
 def test_unsafe(self):
  for name in ('../a','/a','a\\b','D:a'):
   with self.assertRaises(ValueError):inspect_tar(archive([(name,b'x',tarfile.REGTYPE)]))
 def test_no_long_extension(self):
  data=archive([('a'*200,b'x',tarfile.REGTYPE)],tarfile.GNU_FORMAT)
  with self.assertRaises(ValueError):inspect_tar(data)
if __name__=='__main__':unittest.main()
