from pathlib import Path
import sys,json,urllib.error,http.client,hashlib,base64,zipfile,io as memory_io,struct,binascii
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E981_io as io
from tools.E981_request import acquire,URL,HEADERS
Q=io.BASE+'/qualification'
def make_zip(entries,compression=8,archive_comment=b''):
 buffer=memory_io.BytesIO()
 with zipfile.ZipFile(buffer,'w')as z:
  z.comment=archive_comment
  for name,payload,options in entries:
   v=zipfile.ZipInfo(name,(2022,1,1,0,0,0));v.create_system=3;v.compress_type=compression;v.external_attr=((0o040755<<16)|16)if name.endswith('/')else(0o100644<<16)
   for key,value in options.items():setattr(v,key,value)
   z.writestr(v,payload)
 return buffer.getvalue()
def csv_bytes(negative=False):return make_zip([(n,b'Owned invented text\n',{})for n in(['Owned - A.txt']if negative else['Owned - A.txt','Owned - B.txt'])])
def ids_for(c):return dict(ids=['Owned - A','Owned - B'])

def blob(payload):
 h=hashlib.sha1(b'blob '+str(len(payload)).encode()+b'\0'+payload).hexdigest()
 return dict(sha=h,node_id='OwnedNode',size=len(payload),url='https://api.github.com/repos/danielgaskell/voynich/git/blobs/'+h,content=base64.b64encode(payload).decode(),encoding='base64'),dict(blob_SHA1=h,bytes=len(payload))
def catalogue(negative=False):return blob(csv_bytes(negative))[0]
def pin_for(c):return blob(csv_bytes(c.get('negative',False)))[1]

def body(c):
 if c.get('oversize'):return b'x'*(2**20+1)
 return bytes.fromhex(c['body_hex'])if 'body_hex'in c else json.dumps(catalogue(c.get('negative',False)),ensure_ascii=False).encode('utf8')
class Headers:
 def __init__(self,c):self.c=c;self.pairs=c.get('headers',[['Content-Type','application/json; charset=utf-8'],['Content-Length',str(len(body(c)))]])
 def raw_items(self):return self.pairs
 def as_bytes(self):return ('\n'.join(str(k)+': '+str(v)for k,v in self.pairs)+'\n\n').encode()
class Response:
 def __init__(self,c):self.c=c;self.headers=Headers(c);self.read_calls=0;self.closed=False;self.read_limits=[]
 def getcode(self):return self.c.get('status',200)
 def geturl(self):return self.c.get('url',URL)
 def read(self,limit):
  self.read_calls+=1;self.read_limits.append(limit);assert self.read_calls==1 and limit==2**20+1
  if self.c.get('incomplete'):raise http.client.IncompleteRead(body(self.c)[:12],20)
  if self.c.get('read_error'):raise OSError('Owned read error')
  return body(self.c)[:limit]
 def close(self):
  self.closed=True
  if self.c.get('close_error'):raise OSError('Owned close error')
class Opener:
 def __init__(self,c):self.c=c;self.calls=[];self.response=Response(c)
 def open(self,req,timeout):
  self.calls.append([req.full_url,req.get_method(),timeout]);assert self.calls==[[URL,'GET',10]]and req.data is None and{k.lower():v for k,v in req.header_items()}=={k.lower():v for k,v in HEADERS}
  if self.c.get('transport'):raise urllib.error.URLError('Owned transport refusal')
  if self.c.get('http_error'):raise urllib.error.HTTPError(URL,self.c.get('status',500),'Owned error',self.response.headers,self.response)
  return self.response
def packet(folder,c=None):
 io.local(folder).mkdir(parents=True,exist_ok=False);o=Opener(c or{});p=acquire(folder,o);io.write(folder+'/owned_pin.json',pin_for(c or{}));io.write(folder+'/owned_metadata_ids.json',ids_for(c or{}));assert len(o.calls)==1 and o.response.read_calls<=1 and(o.response.closed or o.c.get('transport'));return folder+'/packet.json',p
