"""Owned transport only; live opener is never invoked by these helpers."""
import urllib.error,http.client
from tools import E1032_io as io
from tools.E1032_request import acquire,URL,HEADERS
def make_zip(variant='positive'):
 import io as memory,zipfile
 b=memory.BytesIO()
 entries=[('mixoutALL_shifted.mat',b'OWNED opaque matrix placeholder'),('trajectories.names',b'OWNED documentation placeholder')]
 if variant=='extra':entries.append(('other.bin',b'OWNED extra'))
 if variant=='missing':entries=entries[:1]
 if variant=='nested':entries=[('folder/',b'')]+[('folder/'+n,v)for n,v in entries]
 if variant=='duplicate':entries.append(entries[0])
 with zipfile.ZipFile(b,'w',compression=zipfile.ZIP_DEFLATED)as z:
  for n,v in entries:
   info=zipfile.ZipInfo(n,(2000,1,1,0,0,0));info.compress_type=8;info.external_attr=(0o40755<<16)|16 if n.endswith('/')else(0o100644<<16);z.writestr(info,v)
 return b.getvalue()
GOOD=make_zip()

def archive(names=None,method=0):
 import io as memory,zipfile,warnings
 b=memory.BytesIO()
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',UserWarning)
  with zipfile.ZipFile(b,'w',compression=method)as z:
   z.comment=b'Owned comment'
   for name in ['owned/','owned/a.txt','owned/b.png']if names is None else names:z.writestr(name,b'Owned payload never opened by readers')
 return b.getvalue()

class Headers:
 def __init__(self,c):self.c=c;self.pairs=c.get('headers',[['Content-Type','application/zip']])
 def raw_items(self):return self.pairs
 def as_bytes(self):
  if self.c.get('header_overcap'):return b'X: '+b'x'*(2**20)+b'\n\n'
  return ('\n'.join(k+': '+v for k,v in self.pairs)+'\n\n').encode('utf8')
class Response:
 def __init__(self,c):self.c=c;self.headers=Headers(c);self.data=c.get('body',GOOD);self.data=self.data.encode()if type(self.data)is str else self.data;self.pos=0;self.reads=0;self.closed=False
 def getcode(self):return self.c.get('status',200)
 def geturl(self):return self.c.get('url',URL)
 def read(self,n):
  self.reads+=1
  if self.c.get('poison_read'):raise AssertionError('ineligible body read')
  if self.c.get('incomplete') and self.reads==2:raise http.client.IncompleteRead(b'owned incomplete',100)
  if self.c.get('read_error') and self.reads==2:raise OSError('owned read refusal')
  take=min(n,self.c.get('chunk_size',65536));out=self.data[self.pos:self.pos+take];self.pos+=len(out);return out
 def close(self):
  self.closed=True
  if self.c.get('close_error'):raise OSError('owned close error')
class Opener:
 def __init__(self,c):self.c=c;self.response=Response(c);self.calls=0
 def open(self,req,timeout):
  self.calls+=1;assert self.calls==1 and req.full_url==URL and req.get_method()=='GET' and timeout==10 and req.data is None and {k.lower():v for k,v in req.header_items()}=={k.lower():v for k,v in HEADERS}
  if self.c.get('transport'):raise urllib.error.URLError('owned transport refusal')
  if self.c.get('HTTPError'):raise urllib.error.HTTPError(URL,self.response.getcode(),'Owned',self.response.headers,self.response)
  return self.response
def packet(folder,c=None):
 io.local(folder).mkdir(parents=True,exist_ok=False);o=Opener(c or{});ticks=iter([0,46]) if o.c.get('deadline') else None
 p=acquire(folder,o,clock=(lambda:next(ticks))if ticks else __import__('time').monotonic)
 assert o.calls==1 and (o.response.closed or o.c.get('transport'))
 if o.c.get('poison_read'):assert o.response.reads==0
 return folder+'/packet.json',p
