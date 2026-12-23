import unittest,tempfile,zlib,struct,subprocess
from pathlib import Path
from unittest.mock import patch
from tools.acquire_source2_member import acquire
class Source2AcquisitionTests(unittest.TestCase):
 def recipe(self):
  name='dataset/page.jpg';data=b'fixture image bytes';c=zlib.compressobj(wbits=-15);compressed=c.compress(data)+c.flush();entry=dict(path=name,flags=0,method=8,crc32=zlib.crc32(data),compressed_bytes=len(compressed),bytes=len(data),offset=100);header=struct.pack('<4s5H3I2H',b'PK\x03\x04',20,0,8,0,0,entry['crc32'],len(compressed),len(data),len(name),0);return dict(entry=entry,header_range=[100,129],expected_local_name_bytes=len(name),max_extra_bytes=65535,max_payload_bytes=1000,archive_total_bytes=2000,url='https://example.test/archive.zip',source_crc32=entry['crc32']),header,name.encode()+compressed,data
 def run_fixture(self,fault=None):
  recipe,header,body,data=self.recipe();requests=[]
  def mock(args,**kwargs):
   span=args[args.index('--range')+1];lo,hi=map(int,span.split('-'));requests.append(span);payload=header if len(requests)==1 else body
   if fault=='crc' and len(requests)==2:payload=body[:-1]+bytes([body[-1]^1])
   Path(args[args.index('--output')+1]).write_bytes(payload);total=2001 if fault=='range' else 2000;Path(args[args.index('--dump-header')+1]).write_text(f'HTTP/1.1 206 Partial Content\r\nContent-Range: bytes {lo}-{hi}/{total}\r\n');return subprocess.CompletedProcess(args,0,('200' if fault=='status' else '206')+' https://example.test/archive.zip','')
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d)
   with patch('tools.acquire_source2_member.subprocess.run',mock):
    if fault:
     with self.assertRaises((AssertionError,zlib.error)):acquire(recipe,p/'raw',p/'status.json')
     self.assertTrue((p/'status.json').exists());self.assertFalse((p/'raw/biblia_sample2.jpg').exists())
    else:self.assertEqual(acquire(recipe,p/'raw',p/'status.json').read_bytes(),data)
   self.assertEqual(len(requests),2 if fault in (None,'crc') else 1)
 def test_exact_member(self):self.run_fixture()
 def test_status_stops(self):self.run_fixture('status')
 def test_total_range_stops(self):self.run_fixture('range')
 def test_crc_stops(self):self.run_fixture('crc')
 def test_existing_raw_preserved(self):
  with tempfile.TemporaryDirectory(dir='cache') as d:
   p=Path(d);(p/'raw').mkdir();(p/'raw/sentinel').write_bytes(b'unchanged')
   with self.assertRaises(FileExistsError):acquire(self.recipe()[0],p/'raw',p/'status.json')
   self.assertEqual((p/'raw/sentinel').read_bytes(),b'unchanged')
if __name__=='__main__':unittest.main()
