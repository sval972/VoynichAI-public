from pathlib import Path
import sys,os,urllib.request,urllib.error,http.client,ssl,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E987_io as io
from tools.E987_headers_A import decide
HEADERS=[['User-Agent','VoynichAI-SourceReadiness/1.0'],['Accept','application/json'],['Accept-Encoding','identity']]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None

def acquire(out,url,opener=None):
 fixture=opener is not None
 if fixture:assert io.local(out).is_relative_to(R/(io.BASE+'/qualification'))
 else:
  io.permit();io.guard('OP_E987_authorize_call_v1');spec=io.read(io.SOURCE)
  assert (out,url)in [(spec['private_root']+'/'+str(i),v['url'])for i,v in enumerate(spec['sources'])]
 assert io.local(out).is_dir()and not list(io.local(out).iterdir())
 start=io.now();status=None;pairs=[];decision=decide(None,[]);source_status='TRANSPORT_ERROR';error_type=error_message=close_error_type=close_error_message=None
 entity=partial=header_bytes=response_url=response=None;read_returned=False;calls=0;header_full_bytes=header_full_SHA256=None;header_truncated=False
 req=urllib.request.Request(url,headers=dict(HEADERS),method='GET')
 try:
  if opener is None:opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
  calls+=1
  try:response=opener.open(req,timeout=10)
  except urllib.error.HTTPError as e:response=e
  status=response.getcode();response_url=response.geturl();full_header=response.headers.as_bytes();header_full_bytes=len(full_header);header_full_SHA256=hashlib.sha256(full_header).hexdigest()
  header_bytes=full_header[:2**20];header_truncated=len(full_header)>2**20
  if not header_truncated:pairs=[[k,v]for k,v in response.headers.raw_items()]
  decision=decide(status,pairs)
  if header_truncated:source_status='HEADER_CAPTURE_OVER_CAP'
  elif response_url!=url:source_status='REPORTED_URL_MISMATCH'
  elif decision['status']!='HEADER_READY':source_status=decision['status']
  else:
   source_status='READ_ERROR'
   try:body=response.read(131073);read_returned=True
   except http.client.IncompleteRead as e:
    partial=e.partial[:131073];error_type=type(e).__name__;error_message=str(e)
   else:
    if type(body)is not bytes:raise TypeError('body is not bytes')
    if len(body)>131072:partial=body[:131073];source_status='PARTIAL_ENTITY_OVER_CAP'
    elif decision['declared_length']is not None and len(body)!=decision['declared_length']:partial=body;source_status='PARTIAL_ENTITY_LENGTH_MISMATCH'
    else:entity=body;source_status='COMPLETE_ENTITY'
 except(urllib.error.URLError,http.client.HTTPException,OSError,TimeoutError,ValueError,TypeError,AssertionError)as e:error_type=type(e).__name__;error_message=str(e)
 finally:
  if response is not None:
   try:response.close()
   except(OSError,http.client.HTTPException)as e:close_error_type=type(e).__name__;close_error_message=str(e)
 for name,data in [('headers.bin',header_bytes),('entity.bin',entity),('partial_entity.bin',partial)]:
  if data is not None:io.local(out+'/'+name).open('xb').write(data)
 p=dict(version='E987_SOURCE_PACKET_V1',creator_pid=os.getpid(),parent_pid=os.getppid(),url=url,method='GET',request_headers=HEADERS,started_utc=start,finished_utc=io.now(),logical_open_calls=calls,source_status=source_status,response_status=status,response_url=response_url,header_pairs=pairs,header_decision=decision,header_representation_SHA256=io.sha(out+'/headers.bin')if header_bytes is not None else None,header_capture_truncated=header_truncated,header_full_bytes=header_full_bytes,header_full_SHA256=header_full_SHA256,complete_entity_bytes=len(entity)if entity is not None else None,complete_entity_SHA256=io.sha(out+'/entity.bin')if entity is not None else None,partial_entity_bytes=len(partial)if partial is not None else None,partial_entity_SHA256=io.sha(out+'/partial_entity.bin')if partial is not None else None,error_type=error_type,error_message=error_message,close_error_type=close_error_type,close_error_message=close_error_message,read_call_returned_bytes=read_returned,no_redirect_or_link_follow=True,client_metadata_not_wire_trace=True)
 io.write(out+'/packet.json',p);return p

if __name__=='__main__':
 io.permit();io.guard('OP_E987_authorize_call_v1');s=io.read(io.SOURCE);root=io.local(s['private_root']);assert not root.exists();root.mkdir()
 io.write(s['private_root']+'/ownership.json',dict(scope='E987',utc=io.now(),creator_pid=os.getpid(),parent_pid=os.getppid(),raw_sources_ignored_local_only=True))
 for index,v in enumerate(s['sources']):
  out=s['private_root']+'/'+str(index);io.local(out).mkdir();acquire(out,v['url'])
 print('E987 two registered logical source attempts ended; original private packets retained, no body displayed.')
