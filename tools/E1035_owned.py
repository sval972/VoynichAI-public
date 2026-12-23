"""Owned transport only; live opener is never invoked by these helpers."""
import urllib.error,http.client
from tools import E1035_io as io
from tools.E1035_request import acquire,URL,HEADERS
GOOD='<html><h1>UJI Pen Characters (Version 2)</h1><a href="/owned.zip"><span>Download</span> (owned)</a></html>'
class Headers:
 def __init__(self,c):self.c=c;self.pairs=c.get('headers',[['Content-Type','text/html; charset=utf-8']])
 def raw_items(self):return self.pairs
 def as_bytes(self):
  if self.c.get('header_overcap'):return b'X: '+b'x'*(2**20)+b'\n\n'
  return ('\n'.join(k+': '+v for k,v in self.pairs)+'\n\n').encode('utf8')
class Response:
 def __init__(self,c):self.c=c;self.headers=Headers(c);self.data=c.get('body',GOOD).encode() if type(c.get('body',GOOD))is str else c['body'];self.pos=0;self.reads=0;self.closed=False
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
 io.local(folder).mkdir(parents=True,exist_ok=False);o=Opener(c or{});ticks=iter([0,16]) if o.c.get('deadline') else None
 p=acquire(folder,o,clock=(lambda:next(ticks))if ticks else __import__('time').monotonic)
 assert o.calls==1 and (o.response.closed or o.c.get('transport'))
 if o.c.get('poison_read'):assert o.response.reads==0
 return folder+'/packet.json',p
