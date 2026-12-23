from pathlib import Path
import sys,urllib.request,urllib.error,time,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E899_io import read,write,local,now,permit,BASE
from tools.E896_request import capture,NoRedirect
def main():
 permit();reg=read('data/metadata/E899_preregistration.json');raw=local(BASE+'/raw/entity.bin');raw.parent.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 result=dict(utc=now(),GETs_started=0,success=False,EOF=False,entity_path=raw.relative_to(R).as_posix(),error_type=None,headers_path=BASE+'/run/response_headers.json')
 try:
  req=urllib.request.Request(reg['URL'],headers={'User-Agent':'VoynichAI bounded herbal catalogue research','Accept':'application/json','Accept-Encoding':'identity'},method='GET');opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect());result['GETs_started']=1
  try:response=opener.open(req,timeout=30)
  except urllib.error.HTTPError as e:response=e
  with response:
   write(result['headers_path'],dict(status=response.status,headers=list(response.headers.items()),parsed_representation_not_wire_octets=True));result['status']=response.status;capture(response,raw,reg['entity_byte_cap'],result)
 except Exception as e:result['error_type']=type(e).__name__;write(BASE+'/run/private_request_error.json',dict(type=type(e).__name__,message=str(e)))
 finally:
  result.setdefault('entity_bytes',0);result.setdefault('stream_SHA256',hashlib.sha256(b'').hexdigest());result.update(seconds=time.monotonic()-started,finished_utc=now());write(BASE+'/run/acquisition.json',result)
 print('E899 one request attempt ended; no catalogue content displayed')
if __name__=='__main__':main()
