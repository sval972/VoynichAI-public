import io as buffer,json,hashlib,zipfile,warnings
from email.message import Message
from tools import E1007_io as io
from tools.E1007_request import acquire_one
class Response:
 def __init__(self,raw,url,status,pairs,read_error=None):
  self.raw=raw;self.url=url;self.status=status;self.headers=Message();self.read_error=read_error
  for k,v in pairs:self.headers[k]=v
 def getcode(self):return self.status
 def geturl(self):return self.url
 def read(self,n):
  if self.read_error:raise self.read_error
  return self.raw[:n]
 def close(self):pass
class Opener:
 def __init__(self,raw,status=200,pairs=None,error=False,read_error=None,url=None):self.raw=raw;self.status=status;self.pairs=pairs;self.error=error;self.read_error=read_error;self.url=url;self.calls=0
 def open(self,req,timeout):
  self.calls+=1;assert self.calls==1 and timeout==10
  if self.error:raise OSError('Owned unavailable')
  ps=self.pairs if self.pairs is not None else [['Content-Type','application/zip'],['Content-Length',str(len(self.raw))]]
  return Response(self.raw,req.full_url if self.url is None else self.url,self.status,ps,self.read_error)
def archive(names=None,method=0):
 b=buffer.BytesIO()
 with warnings.catch_warnings():
  warnings.simplefilter('ignore',UserWarning)
  with zipfile.ZipFile(b,'w',compression=method)as z:
   z.comment=b'Owned comment'
   for name in ['owned/','owned/a.txt','owned/b.png']if names is None else names:z.writestr(name,b'Owned payload never opened by readers')
 return b.getvalue()
def pin(raw):return dict(bytes=len(raw),blob_SHA1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
def pair(root,bodies=None,error_slot=None,options=None):
 assert io.local(root).is_relative_to(io.local(io.BASE+'/qualification'));io.local(root).mkdir(parents=True,exist_ok=False);bs=[archive(),archive(method=8)]if bodies is None else bodies;paths=[];pins=[]
 for n in range(2):
  opts={}if options is None else options.get(n,{});o=Opener(bs[n],error=error_slot==n,**opts);acquire_one(n,root+'/'+str(n),o);assert o.calls==1;paths.append(root+'/'+str(n)+'/packet.json');pins.append(pin(bs[n]))
 return paths,pins
