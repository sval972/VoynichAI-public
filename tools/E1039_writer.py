import gzip,hashlib
from tools import E1039_io as io
class CompressedCap(ValueError):pass
class Limited:
 def __init__(self,file,cap):self.file=file;self.cap=cap;self.overflow=False
 def write(self,data):
  if self.overflow:raise CompressedCap('compressed_ledger_cap')
  remaining=max(0,self.cap+1-self.file.tell());self.file.write(data[:remaining])
  if len(data)>remaining or self.file.tell()>self.cap:self.overflow=True;raise CompressedCap('compressed_ledger_cap')
  return len(data)
 def flush(self):return self.file.flush()
 def tell(self):return self.file.tell()
class Writer:
 def __init__(self,path,p):
  assert type(p['ledger_compressed_cap'])is int and p['ledger_compressed_cap']>=32
  self.path=io.local(path);self.p=p;self.file=self.path.open('xb');self.limited=Limited(self.file,p['ledger_compressed_cap']);self.gzip=gzip.GzipFile(filename='',fileobj=self.limited,mode='wb',compresslevel=3,mtime=0);self.count=self.bytes=0;self.digest=hashlib.sha256();self.done=None
 def add(self,row):
  raw=io.canonical(row)
  if len(raw)>self.p['record_logical_cap']or self.bytes+len(raw)>self.p['ledger_logical_cap']or self.count>=self.p['record_cap']:raise ValueError('record_or_decoded_ledger_cap')
  self.gzip.write(raw);self.bytes+=len(raw);self.count+=1;self.digest.update(raw)
 def receipt(self):
  if self.done is not None:return dict(self.done)
  try:self.gzip.close()
  except CompressedCap:self.limited.overflow=True
  finally:self.file.close()
  self.done=dict(status='INCOMPLETE_CONTAINER'if self.limited.overflow else'COMPLETE',rows=self.count,decoded_bytes=self.bytes,decoded_SHA256=self.digest.hexdigest(),compressed_bytes=self.path.stat().st_size,compressed_SHA256=io.sha(self.path.relative_to(io.R).as_posix()));return dict(self.done)
