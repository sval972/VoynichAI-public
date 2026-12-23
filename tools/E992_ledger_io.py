"""Shared lossless result container, never source text or a scientific selector."""
import gzip,hashlib,json,zlib
from pathlib import Path
def canonical(value):return(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
class Writer:
 def __init__(self,path,cap):
  self.path=Path(path);self.file=self.path.open('xb');self.gzip=gzip.GzipFile(filename='',mode='wb',compresslevel=3,fileobj=self.file,mtime=0);self.cap=cap;self.bytes=0;self.rows=0;self.hash=hashlib.sha256();self.closed=False
 def add(self,row):
  raw=canonical(row)
  if len(raw)>2**20 or self.bytes+len(raw)>self.cap:raise ValueError('logical ledger cap')
  self.gzip.write(raw);self.hash.update(raw);self.bytes+=len(raw);self.rows+=1
 def close(self):
  if not self.closed:self.gzip.close();self.file.close();self.closed=True
 def receipt(self):
  self.close()
  with self.path.open('rb')as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
  return dict(status='COMPLETE',rows=self.rows,decoded_bytes=self.bytes,decoded_SHA256=self.hash.hexdigest(),compressed_bytes=self.path.stat().st_size,compressed_SHA256=digest)
def equal_complete(left,right,left_receipt,right_receipt,cap):
 if not all(Path(p).is_file()for p in [left,right]):return False
 if left_receipt!=right_receipt or left_receipt.get('status')!='COMPLETE':return False
 for p,r in [(left,left_receipt),(right,right_receipt)]:
  if Path(p).stat().st_size!=r['compressed_bytes']:return False
  with Path(p).open('rb')as f:
   if hashlib.file_digest(f,'sha256').hexdigest()!=r['compressed_SHA256']:return False
 digest=hashlib.sha256();size=0;rows=0
 try:
  with gzip.open(left,'rb')as a,gzip.open(right,'rb')as b:
   while True:
    x=a.read(2**20);y=b.read(2**20)
    if x!=y:return False
    if not x:break
    size+=len(x);rows+=x.count(b'\n')
    if size>cap:return False
    digest.update(x)
 except(OSError,EOFError,ValueError,zlib.error):return False
 return size==left_receipt['decoded_bytes']and digest.hexdigest()==left_receipt['decoded_SHA256']and rows==left_receipt['rows']
