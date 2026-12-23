from pathlib import Path
import sys,urllib.error
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1026_io as io
from tools.E1026_request import acquire,URL,HEADERS
Q=io.BASE+'/qualification';GOOD='https://www.preprints.org/manuscript/202602.0301/v1'
class Headers:
 def __init__(self,c):self.c=c;self.pairs=c.get('headers',[['Location',GOOD]])
 def raw_items(self):return self.pairs
 def as_bytes(self):
  if self.c.get('oversize'):return b'X-Stub: '+b'x'*(2**20)+b'\n\n'
  if self.c.get('metadata_overcap'):return b'X-Stub: represented\n\n'
  return ('\n'.join(str(row[0])+': '+str(row[1])for row in self.pairs)+'\n\n').encode('utf8')
class Response:
 def __init__(self,c):self.c=c;self.headers=Headers(c);self.read_calls=0;self.closed=False
 def getcode(self):return self.c.get('status',302)
 def geturl(self):return self.c.get('url',URL)
 def read(self,*args):self.read_calls+=1;raise AssertionError('HEAD body collection forbidden')
 def close(self):
  self.closed=True
  if self.c.get('close_error'):raise OSError('Owned close error')
class Opener:
 def __init__(self,c):self.c=c;self.calls=[];self.response=Response(c)
 def open(self,req,timeout):
  self.calls.append([req.full_url,req.get_method(),timeout]);assert self.calls==[[URL,'HEAD',10]]and req.data is None and {k.lower():v for k,v in req.header_items()}=={k.lower():v for k,v in HEADERS}
  if self.c.get('transport'):raise urllib.error.URLError('Owned transport refusal')
  return self.response
def packet(folder,c=None):
 io.local(folder).mkdir(parents=True,exist_ok=False);o=Opener(c or{});p=acquire(folder,o);assert len(o.calls)==1 and o.response.read_calls==0 and(o.response.closed or o.c.get('transport'));return folder+'/packet.json',p
