import gzip,hashlib
from tools.E896_common import local
from tools.E844_io import decode
class Reader:
 def __init__(self,source,stream_cap,line_cap,record_cap):self.source=source;self.stream_cap=stream_cap;self.line_cap=line_cap;self.record_cap=record_cap;self.size=0;self.rows=0;self.digest=hashlib.sha256();self.complete=False
 def __iter__(self):
  with gzip.open(local(self.source['path']),'rb')as f:
   while True:
    raw=f.readline(self.line_cap+1)
    if not raw:break
    if len(raw)>self.line_cap or not raw.endswith(b'\n'):raise ValueError('line frame')
    self.size+=len(raw);self.rows+=1
    if self.size>self.stream_cap or self.rows>self.record_cap:raise ValueError('decoded stream cap')
    self.digest.update(raw);yield decode(raw)
  self.complete=True
 def frame(self):
  if not self.complete:raise ValueError('incomplete input')
  return dict(compressed_bytes=self.source['bytes'],compressed_SHA256=self.source['sha256'],decoded_bytes=self.size,decoded_SHA256=self.digest.hexdigest(),records=self.rows)
