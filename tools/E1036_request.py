"""One exact GET; complete/partial raw preservation, no linked request."""
from pathlib import Path
import sys,os,ssl,urllib.request,urllib.error,http.client,hashlib,json,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1036_io as io
from tools.E1036_header_gate import gate,CAP
URL='https://archive.ics.uci.edu/static/public/177/uji+pen+characters+version+2.zip';HEADERS=[['User-Agent','VoynichAI-SourceReadiness/1.0'],['Accept','application/octet-stream'],['Accept-Encoding','identity']]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def acquire(out,opener=None,clock=time.monotonic):
 if opener is not None:assert io.local(out).is_relative_to(R/(io.BASE+'/qualification'))
 else:
  io.permit();g=io.guard('OP_E1036_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');s=io.read(io.SPEC)
  assert out==io.BASE+'/raw' and i['creator_pid']==g['worker_pid'] and i['method']==s['method']=='GET' and i['url']==s['url']==URL and i['headers']==s['request_headers']==HEADERS and i['freeze_SHA256']==io.sha(io.FREEZE) and i['source_spec_SHA256']==io.sha(io.SPEC) and i['request_code_SHA256']==io.sha('tools/E1036_request.py')
 root=io.local(out);assert root.is_dir() and not list(root.iterdir());response=None;started=io.now();calls=reads=observed=retained=0;status=reported=pairs=full=complete=partial=None;headers_gate=None;body_started=False;eof=False;body_complete=False;state='CAPTURE_ERROR';error_type=error_message=close_type=close_message=None
 try:
  if opener is None:opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
  req=urllib.request.Request(URL,method='GET',headers=dict(HEADERS));calls+=1
  try:response=opener.open(req,timeout=10)
  except urllib.error.HTTPError as e:response=e
  status=response.getcode();reported=response.geturl();full=response.headers.as_bytes()
  if len(full)>2**20:partial=full[:65536];state='PARTIAL_HEADERS_OVER_CAP'
  else:
   complete=full;pairs=[[k,v] for k,v in response.headers.raw_items()];headers_gate=gate(status,reported,pairs,URL);state='HEADER_REFUSAL'
   if headers_gate['eligible'] is True:
    body_started=True;state='PARTIAL_BODY';start=clock()
    with(root/'retained_entity.bin').open('xb')as f:
     def keep(chunk):
      nonlocal observed,retained
      if type(chunk)is not bytes:raise TypeError('body bytes type')
      observed+=len(chunk);take=chunk[:max(0,CAP-retained)];f.write(take);retained+=len(take)
     while True:
      if clock()-start>45:raise TimeoutError('entity deadline')
      size=min(65536,CAP+1-observed);assert size>0;reads+=1
      try:chunk=response.read(size)
      except http.client.IncompleteRead as e:keep(e.partial);raise
      if type(chunk)is not bytes or len(chunk)>size:raise TypeError('read contract')
      keep(chunk)
      if clock()-start>45:raise TimeoutError('entity deadline')
      if not chunk:eof=True;break
      if observed>CAP:raise ValueError('entity cap')
    if headers_gate['declared_length'] is not None and observed!=headers_gate['declared_length']:raise ValueError('declared entity length mismatch')
    body_complete=True;state='COMPLETE_BODY'
 except(urllib.error.URLError,http.client.HTTPException,OSError,TimeoutError,ValueError,TypeError,AssertionError)as e:
  error_type=type(e).__name__;error_message=str(e)
  if response is None:state='TRANSPORT_ERROR'
 finally:
  if response is not None:
   try:response.close()
   except(OSError,http.client.HTTPException)as e:close_type=type(e).__name__;close_message=str(e);state='CLOSE_ERROR'
 if complete is not None:(root/'headers.bin').open('xb').write(complete)
 if partial is not None:(root/'partial_headers.bin').open('xb').write(partial)
 body=root/'retained_entity.bin';p=dict(version='E1036_GET_PACKET_V1',creator_pid=os.getpid(),parent_pid=os.getppid(),url=URL,method='GET',request_headers=HEADERS,started_utc=started,finished_utc=io.now(),logical_open_calls=calls,entity_read_calls=reads,explicit_observed_body_bytes=observed,entity_retained_bytes=retained,entity_SHA256=io.sha(body.relative_to(R)) if body.exists() else None,body_file_created=body_started,body_EOF=eof,body_complete=body_complete,source_status=state,response_status=status,response_url=reported,header_pairs=pairs,header_gate=headers_gate,complete_header_bytes=len(complete)if complete is not None else None,complete_header_SHA256=hashlib.sha256(complete).hexdigest()if complete is not None else None,full_client_header_bytes=len(full)if full is not None else None,full_client_header_SHA256=hashlib.sha256(full).hexdigest()if full is not None else None,partial_header_bytes=len(partial)if partial is not None else None,partial_header_SHA256=hashlib.sha256(partial).hexdigest()if partial is not None else None,error_type=error_type,error_message=error_message,close_error_type=close_type,close_error_message=close_message,no_redirect_follow=True,client_metadata_not_wire_trace=True)
 if len(json.dumps(p,ensure_ascii=True,indent=2).encode())>2**20 and pairs is not None:p['header_pairs']=None;p['source_status']='HEADER_PAIR_METADATA_OVER_CAP'
 assert len(json.dumps(p,ensure_ascii=True,indent=2).encode())<=2**20;io.write(out+'/packet.json',p);return p
if __name__=='__main__':acquire(io.BASE+'/raw');print('E1036 sole opaque bundle GET ended; no body/header/error/member values displayed or member opened.')
