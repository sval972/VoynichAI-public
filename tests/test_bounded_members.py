import tempfile,unittest,struct,zlib,subprocess
from pathlib import Path
from unittest.mock import patch
from src.corpus.bounded_members import MemberAcquirer
class BoundedMemberTests(unittest.TestCase):
 def fixture(self):
  name='BiblIA_dataset/group/a.xml';data=b'<source/>';c=zlib.compressobj(wbits=-15);body=c.compress(data)+c.flush();e=dict(path=name,flags=0,method=8,crc32=zlib.crc32(data),compressed_bytes=len(body),bytes=len(data),offset=100);h=struct.pack('<4s5H3I2H',b'PK\x03\x04',20,0,8,0,0,e['crc32'],len(body),len(data),len(name),0);return e,h,name.encode()+body,data
 def exercise(self,fault=None,cap=1000,requests=16):
  e,h,payload,data=self.fixture();calls=[]
  def mock(args,**kwargs):
   calls.append(args);start,end=map(int,args[args.index('--range')+1].split('-'));b=h if len(calls)==1 else payload
   if fault=='crc' and len(calls)==2:b=payload[:-1]+bytes([payload[-1]^1])
   Path(args[args.index('--output')+1]).write_bytes(b);total=2001 if fault=='range' else 2000;Path(args[args.index('--dump-header')+1]).write_text(f'HTTP/1.1 206 Partial Content\r\nContent-Range: bytes {start}-{end}/{total}\r\n');return subprocess.CompletedProcess(args,0,('200' if fault=='status' else '206')+' https://example.test','')
  with tempfile.TemporaryDirectory(dir='cache') as d:
   a=MemberAcquirer(Path(d)/'raw',Path(d)/'ledger.json','https://example.test',2000,requests,cap)
   with patch('src.corpus.bounded_members.subprocess.run',mock):
    if fault or cap<100 or requests<2:
     with self.assertRaises((ValueError,zlib.error,AssertionError)):a.acquire(e,'fit01_xml')
    else:self.assertEqual(Path(a.acquire(e,'fit01_xml')['path']).read_bytes(),data)
   self.assertTrue((Path(d)/'ledger.json').exists());return len(calls)
 def test_exact(self):self.assertEqual(self.exercise(),2)
 def test_status(self):self.assertEqual(self.exercise('status'),1)
 def test_range(self):self.assertEqual(self.exercise('range'),1)
 def test_crc(self):self.assertEqual(self.exercise('crc'),2)
 def test_bytes_cap(self):self.assertEqual(self.exercise(cap=20),0)
 def test_request_cap(self):self.assertEqual(self.exercise(requests=1),1)
 def test_raw_existing(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   with self.assertRaises(FileExistsError):MemberAcquirer(d,Path(d)/'ledger.json','url',2000)
 def test_unsafe_stem(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   a=MemberAcquirer(Path(d)/'raw',Path(d)/'ledger.json','url',2000)
   with self.assertRaises(ValueError):a.request('../escape',1,5)
 def test_member_traversal(self):
  e,*_=self.fixture();e['path']='../a.xml'
  with tempfile.TemporaryDirectory(dir='cache') as d:
   a=MemberAcquirer(Path(d)/'raw',Path(d)/'ledger.json','url',2000)
   with self.assertRaises(ValueError):a.acquire(e,'safe')
if __name__=='__main__':unittest.main()
