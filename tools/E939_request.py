from pathlib import Path
import sys,time,hashlib,urllib.request,urllib.error,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E939_io as io
from tools.E939_headers import gate as A
from tools.E939_headers_reference import gate as B
HEADERS={'User-Agent':'VoynichAI bounded bibliography metadata research','Accept':'application/json','Accept-Encoding':'identity'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
def body(response,dest,gate,result,clock=time.monotonic):
 started=clock();size=0;h=hashlib.sha256()
 with dest.open('xb')as f:
  while True:
   if clock()-started>20:raise TimeoutError('body clock')
   chunk=response.read(65536)
   if not chunk:result['EOF']=True;break
   if size+len(chunk)>io.CAP:raise ValueError('retained cap')
   f.write(chunk);h.update(chunk);size+=len(chunk);result.update(entity_bytes=size,stream_SHA256=h.hexdigest())
 if gate['declared_length']is not None and size!=gate['declared_length']:raise ValueError('length mismatch')
 result.update(success=True,entity_bytes=size,stream_SHA256=h.hexdigest())
def capture(opener,root,raw):
 path=io.local(raw);path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists();started=time.monotonic()
 r=dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),URL=io.URL,GET_attempts=0,success=False,EOF=False,entity_path=raw,error_type=None,stage='NOT_READY_SOURCE_ACQUISITION',metadata_gates=None)
 try:
  r['GET_attempts']=1
  try:response=opener()
  except urllib.error.HTTPError as e:response=e
  with response:
   p=dict(status=response.status,resolved_url=response.geturl(),headers=[[k,v]for k,v in response.headers.items()],parsed_not_wire_octets=True);io.write(root+'/response_headers.json',p)
   a=A(p);b=B(p);r['metadata_gates']=dict(producer=a,reference=b)
   if a!=b:r['stage']='NOT_READY_HEADER_DISAGREEMENT'
   elif not a['eligible']:r['stage']='NOT_READY_SOURCE_METADATA'
   else:r['stage']='NOT_READY_SOURCE_ENTITY';body(response,path,a,r);r['stage']='JSON_ENTITY_READY'
 except Exception as e:
  r['error_type']=type(e).__name__;io.write(root+'/private_error.json',dict(type=type(e).__name__,message=str(e)))
 finally:
  r.update(finished_utc=io.now(),seconds=time.monotonic()-started,retained_entity_bytes=path.stat().st_size if path.exists()else 0,retained_entity_SHA256=io.sha(raw)if path.exists()else None);io.write(root+'/acquisition.json',r)
 return r
if __name__=='__main__':
 io.permit();assert io.read(io.REG)['URL']==io.URL;root=io.BASE+'/run/request';io.local(root).mkdir(parents=True,exist_ok=False)
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 capture(lambda:opener.open(urllib.request.Request(io.URL,headers=HEADERS,method='GET'),timeout=10),root,io.RAW)
 print('E939 soleGET metadata request actor ended; no body/header/privateerror values displayed.')
