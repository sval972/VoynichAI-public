from pathlib import Path
import sys,time,hashlib,urllib.request,urllib.error,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
from tools.E923_headers import gate as A
from tools.E923_headers_reference import gate as B
HEADERS={'User-Agent':'VoynichAI bounded annotation source metadata research','Accept':'text/html','Accept-Encoding':'identity'}
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
def packet(response):return dict(status=response.status,resolved_url=response.geturl(),headers=[[k,v]for k,v in response.headers.items()],parsed_not_wire_octets=True)
def body(response,dest,elig,result):
 start=time.monotonic();total=0;h=hashlib.sha256()
 with dest.open('xb')as f:
  while True:
   if time.monotonic()-start>15:raise TimeoutError('body clock')
   b=response.read(65536)
   if not b:result['EOF']=True;break
   if total+len(b)>io.CAP:raise ValueError('body cap')
   f.write(b);h.update(b);total+=len(b)
   result.update(entity_bytes=total,stream_SHA256=h.hexdigest())
 if elig['declared_length']is not None and total!=elig['declared_length']:raise ValueError('length mismatch')
 result.update(success=True,entity_bytes=total,stream_SHA256=h.hexdigest())
def capture(open_request,root,raw):
 result=dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),URL=io.URL,request_methods=[],success=False,EOF=False,entity_path=raw,error_type=None,stage='NOT_READY_HEAD_ACQUISITION',metadata_gates=[])
 path=io.local(raw);path.parent.mkdir(parents=True,exist_ok=True);assert not path.exists()
 try:
  for method in ['HEAD','GET']:
   result['stage']='NOT_READY_'+method+'_ACQUISITION'
   result['request_methods'].append(method)
   try:response=open_request(method)
   except urllib.error.HTTPError as e:response=e
   with response:
    p=packet(response);io.write(root+'/'+method+'_headers.json',p);a=A(p);b=B(p)
    result['metadata_gates'].append(dict(method=method,producer=a,reference=b))
    if a!=b:result['stage']='NOT_READY_METADATA_DISAGREEMENT';break
    if not a['eligible']:result['stage']='NOT_READY_'+method+'_METADATA';break
    if method=='GET':
     result['stage']='NOT_READY_GET_ENTITY';body(response,path,a,result)
     result['decoder']=a['decoder'];result['stage']='ELIGIBLE_HTML_ENTITY'
 except Exception as e:
  result['error_type']=type(e).__name__;io.write(root+'/private_error.json',dict(type=type(e).__name__,message=str(e)))
 finally:
  result.update(finished_utc=io.now(),retained_entity_bytes=path.stat().st_size if path.exists()else 0,retained_entity_SHA256=io.sha(raw)if path.exists()else None)
  io.write(root+'/acquisition.json',result)
 return result
def main():
 io.permit();assert io.read(io.REG)['URL']==io.URL
 root=io.BASE+'/run/request';io.local(root).mkdir(parents=True,exist_ok=False)
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def request(method):return opener.open(urllib.request.Request(io.URL,headers=HEADERS,method=method),timeout=10)
 capture(request,root,io.RAW);print('E923 bounded request actor ended; no source/header/error values displayed.')
if __name__=='__main__':main()
