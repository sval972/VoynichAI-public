"""One bounded HTML GET; response metadata is a client representation, not wire."""
from pathlib import Path
import sys,os,urllib.request,urllib.error,http.client,ssl
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E973_io as io
from tools.E973_headers_A import decide
URL='https://api.crossref.org/works?query.title=Cipher+Key+Instructions+in+Early+Modern+Europe%3A+Analysis+and+Text+Edition&rows=3&select=DOI%2Ctitle%2CURL%2Clink%2Ctype%2Cissued'
HEADERS=[['User-Agent','VoynichAI-SourceReadiness/1.0'],['Accept','application/json'],['Accept-Encoding','identity']]
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def acquire(out,opener=None):
 fixture=opener is not None
 if fixture:assert io.local(out).is_relative_to(R/(io.BASE+'/qualification'))
 else:io.permit();assert out==io.BASE+'/raw';io.guard('OP_E973_authorize_call_v1');assert io.read(io.BASE+'/tool_intent.json')['url']==URL
 assert io.local(out).is_dir()and not list(io.local(out).iterdir());started=io.now();status=None;pairs=[];decision=decide(None,[]);source_status='TRANSPORT_ERROR';error_type=error_message=None;close_error_type=close_error_message=None;entity=None;partial=None;header_bytes=None;response_url=None;response=None;read_returned=False;calls=0
 req=urllib.request.Request(URL,headers=dict(HEADERS),method='GET')
 try:
  if opener is None:opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
  calls+=1
  try:response=opener.open(req,timeout=10)
  except urllib.error.HTTPError as e:response=e
  status=response.getcode();response_url=response.geturl();pairs=[[k,v]for k,v in response.headers.raw_items()];header_bytes=response.headers.as_bytes();assert len(header_bytes)<=2**20;decision=decide(status,pairs)
  if response_url!=URL:source_status='REPORTED_URL_MISMATCH'
  elif decision['status']!='HEADER_READY':source_status=decision['status']
  else:
   source_status='READ_ERROR'
   try:
    body=response.read(2**20+1);read_returned=True
   except http.client.IncompleteRead as e:partial=e.partial;error_type=type(e).__name__;error_message=str(e)
   else:
    if type(body)is not bytes:raise TypeError('body is not bytes')
    if len(body)>2**20:partial=body;source_status='PARTIAL_ENTITY_OVER_CAP'
    elif decision['declared_length']is not None and len(body)!=decision['declared_length']:partial=body;source_status='PARTIAL_ENTITY_LENGTH_MISMATCH'
    else:entity=body;source_status='COMPLETE_ENTITY'
 except(urllib.error.URLError,http.client.HTTPException,OSError,TimeoutError,ValueError,TypeError)as e:error_type=type(e).__name__;error_message=str(e)
 finally:
  if response is not None:
   try:response.close()
   except(OSError,http.client.HTTPException)as e:close_error_type=type(e).__name__;close_error_message=str(e)
 assert calls in [0,1]
 if header_bytes is not None:io.local(out+'/headers.bin').open('xb').write(header_bytes)
 if entity is not None:io.local(out+'/entity.bin').open('xb').write(entity)
 if partial is not None:
  assert type(partial)is bytes and len(partial)<=2**20+1;io.local(out+'/partial_entity.bin').open('xb').write(partial)
 packet=dict(version='E973_SOURCE_PACKET_V1',creator_pid=os.getpid(),parent_pid=os.getppid(),url=URL,method='GET',request_headers=HEADERS,started_utc=started,finished_utc=io.now(),logical_open_calls=calls,source_status=source_status,response_status=status,response_url=response_url,header_pairs=pairs,header_decision=decision,header_representation_SHA256=io.sha(out+'/headers.bin')if header_bytes is not None else None,complete_entity_bytes=len(entity)if entity is not None else None,complete_entity_SHA256=io.sha(out+'/entity.bin')if entity is not None else None,partial_entity_bytes=len(partial)if partial is not None else None,partial_entity_SHA256=io.sha(out+'/partial_entity.bin')if partial is not None else None,error_type=error_type,error_message=error_message,close_error_type=close_error_type,close_error_message=close_error_message,read_call_returned_bytes=read_returned,no_redirect_or_link_follow=True,client_metadata_not_wire_trace=True)
 io.write(out+'/packet.json',packet);return packet
if __name__=='__main__':acquire(io.BASE+'/raw');print('E973 one logical source attempt ended; raw packet retained, no body displayed.')
