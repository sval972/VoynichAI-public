import zlib,hashlib,json
from tools.E896_common import local
def strict(raw):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d:raise ValueError('duplicate JSON key')
   d[k]=v
  return d
 def nonfinite(x):raise ValueError('nonfinite JSON')
 obj=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=nonfinite);pending=[obj]
 while pending:
  x=pending.pop()
  if type(x)==str:
   if any(55296<=ord(c)<=57343 for c in x):raise ValueError('surrogate')
  elif type(x)==list:pending.extend(x)
  elif type(x)==dict:pending.extend(x);pending.extend(x.values())
 return obj
def unpack(raw,cap):
 if type(raw)!=bytes or type(cap)!=int or cap<0:raise ValueError('gzip input')
 rest=raw;pieces=[];size=0;members=0;padding=0
 while rest:
  if members and not rest.strip(b'\0'):padding=len(rest);rest=b'';break
  decoder=zlib.decompressobj(31);out=decoder.decompress(rest,cap-size+1);size+=len(out)
  if size>cap or decoder.unconsumed_tail or not decoder.eof:raise ValueError('gzip cap/truncation')
  pieces.append(out);members+=1;rest=decoder.unused_data
 if not members:raise ValueError('missing gzip member')
 return b''.join(pieces),members,padding
class Reader:
 def __init__(self,source,stream_cap,line_cap,record_cap):self.source=source;self.stream_cap=stream_cap;self.line_cap=line_cap;self.record_cap=record_cap;self.complete=False;self.size=self.rows=0;self.hash=None;self.members=None;self.padding=None
 def __iter__(self):
  body,self.members,self.padding=unpack(local(self.source['path']).read_bytes(),self.stream_cap);self.size=len(body);self.hash=hashlib.sha256(body).hexdigest();cursor=0
  while cursor<len(body):
   end=body.find(b'\n',cursor)
   if end<0 or end+1-cursor>self.line_cap:raise ValueError('JSONL frame')
   self.rows+=1
   if self.rows>self.record_cap:raise ValueError('record cap')
   raw=body[cursor:end+1];cursor=end+1;yield strict(raw)
  self.complete=True
 def frame(self):
  if not self.complete:raise ValueError('stream incomplete')
  return {'compressed_bytes':self.source['bytes'],'compressed_SHA256':self.source['sha256'],'decoded_bytes':self.size,'decoded_SHA256':self.hash,'records':self.rows}
