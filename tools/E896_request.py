"""One no-redirect verified-TLS GET; raw entity preserved without JSON interpretation."""
from pathlib import Path
import sys,urllib.request,urllib.error,time,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,local,now,permit,BASE
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
def capture(response,raw,cap,result):
 if response.status!=200:raise ValueError('non200')
 if response.headers.get('Content-Encoding','identity').lower()!='identity':raise ValueError('content encoding')
 if response.headers.get_content_type()!='application/json':raise ValueError('content type')
 lens=response.headers.get_all('Content-Length',[])
 if len(lens)>1 or (lens and not lens[0].isdigit()):raise ValueError('content length')
 length=int(lens[0])if lens else None
 if length is not None and length>cap:raise ValueError('declared cap')
 started=time.monotonic();h=hashlib.sha256();size=0
 with raw.open('xb')as f:
  while True:
   if time.monotonic()-started>50:raise TimeoutError('entity deadline')
   b=response.read(65536)
   if not b:result['EOF']=True;break
   if size+len(b)>cap:raise ValueError('entity cap')
   f.write(b);h.update(b);size+=len(b)
   result.update(entity_bytes=size,stream_SHA256=h.hexdigest())
 if length is not None and length!=size:raise ValueError('length mismatch')
 result.update(entity_bytes=size,stream_SHA256=h.hexdigest(),success=True)
def main():
 permit();reg=read('data/metadata/E896_preregistration.json');raw=local('data/raw/catalogue/E896/entity.bin');raw.parent.mkdir(parents=True,exist_ok=True)
 assert not raw.exists();started=time.monotonic();h=hashlib.sha256();size=0;result=dict(utc=now(),GETs_started=0,success=False,EOF=False,entity_path=raw.relative_to(R).as_posix(),error_type=None,headers_path=BASE+'/run/response_headers.json')
 try:
  req=urllib.request.Request(reg['URL'],headers={'User-Agent':'VoynichAI bounded catalogue metadata research','Accept':'application/json','Accept-Encoding':'identity'},method='GET')
  opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect());result['GETs_started']=1
  try:response=opener.open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response:
   headers=list(response.headers.items());write(result['headers_path'],dict(status=response.status,headers=headers,parsed_representation_not_wire_octets=True));result['status']=response.status
   capture(response,raw,reg['entity_byte_cap'],result)
 except Exception as e:
  result['error_type']=type(e).__name__
  write(BASE+'/run/private_request_error.json',dict(type=type(e).__name__,message=str(e)))
 finally:
  result.setdefault('entity_bytes',0);result.setdefault('stream_SHA256',hashlib.sha256(b'').hexdigest());result.update(seconds=time.monotonic()-started,finished_utc=now());write(BASE+'/run/acquisition.json',result)
 print('E896 one-GET worker ended; no response body displayed')
if __name__=='__main__':main()
