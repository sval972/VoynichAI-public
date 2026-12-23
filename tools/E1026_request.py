"""One HEAD. Never calls response.read; header representations are not wire bytes."""
from pathlib import Path
import sys,os,ssl,urllib.request,urllib.error,http.client,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1026_io as io
URL='http://amadi.univ-lr.fr/ICFHR2016_Contest/index.php/download-123';HEADERS=[['User-Agent','VoynichAI-SourceReadiness/1.0'],['Accept','*/*'],['Accept-Encoding','identity']]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def acquire(out,opener=None):
 if opener is not None:assert io.local(out).is_relative_to(R/(io.BASE+'/qualification'))
 else:io.permit();io.guard('OP_E1026_authorize_call_v1');assert out==io.BASE+'/raw'and io.read(io.BASE+'/tool_intent.json')['method']=='HEAD'
 assert io.local(out).is_dir()and not list(io.local(out).iterdir());start=io.now();calls=0;response=None;status=None;reported=None;pairs=None;complete=partial=None;full=None;state='TRANSPORT_ERROR';error_type=error_message=close_error_type=close_error_message=None
 try:
  if opener is None:opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
  req=urllib.request.Request(URL,method='HEAD',headers=dict(HEADERS));calls+=1
  try:response=opener.open(req,timeout=10)
  except urllib.error.HTTPError as e:response=e
  status=response.getcode();reported=response.geturl();full=response.headers.as_bytes()
  if len(full)>2**20:partial=full[:65536];state='PARTIAL_HEADERS_OVER_CAP'
  else:complete=full;pairs=[[k,v]for k,v in response.headers.raw_items()];state='COMPLETE_HEADERS'if reported==URL else'REPORTED_URL_MISMATCH'
 except(urllib.error.URLError,http.client.HTTPException,OSError,TimeoutError,ValueError,TypeError)as e:
  error_type=type(e).__name__;error_message=str(e)
  if complete is not None:state='HEADER_PAIRS_UNAVAILABLE'
 finally:
  if response is not None:
   try:response.close()
   except(OSError,http.client.HTTPException)as e:close_error_type=type(e).__name__;close_error_message=str(e)
 if complete is not None:io.local(out+'/headers.bin').open('xb').write(complete)
 if partial is not None:io.local(out+'/partial_headers.bin').open('xb').write(partial)
 p=dict(version='E1026_HEAD_PACKET_V1',creator_pid=os.getpid(),parent_pid=os.getppid(),url=URL,method='HEAD',request_headers=HEADERS,started_utc=start,finished_utc=io.now(),logical_open_calls=calls,source_status=state,response_status=status,response_url=reported,header_pairs=pairs,complete_header_bytes=len(complete)if complete is not None else None,complete_header_SHA256=hashlib.sha256(complete).hexdigest()if complete is not None else None,full_client_header_bytes=len(full)if full is not None else None,full_client_header_SHA256=hashlib.sha256(full).hexdigest()if full is not None else None,partial_header_bytes=len(partial)if partial is not None else None,partial_header_SHA256=hashlib.sha256(partial).hexdigest()if partial is not None else None,error_type=error_type,error_message=error_message,close_error_type=close_error_type,close_error_message=close_error_message,entity_read_calls=0,entity_retained_bytes=0,no_redirect_follow=True,client_metadata_not_wire_trace=True)
 if len(json.dumps(p,ensure_ascii=True,indent=2).encode())>2**20 and pairs is not None:p['header_pairs']=None;p['source_status']='HEADER_PAIR_METADATA_OVER_CAP'
 assert len(json.dumps(p,ensure_ascii=True,indent=2).encode())<=2**20;io.write(out+'/packet.json',p);return p
if __name__=='__main__':acquire(io.BASE+'/raw');print('E1026 one HEAD attempt ended; no response body collected or metadata displayed.')
