"""Two fixed metadata endpoints, one no-redirect logical attempt per slot."""
from pathlib import Path
import sys,os,urllib.request,urllib.error,http.client,ssl
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E1007_headers_A import decide
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):return None
def acquire_one(slot,out,opener=None):
 s=io.read(io.SOURCE);url=s['urls'][slot];headers=s['request_headers'];fixture=opener is not None
 if fixture:assert io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))
 else:io.permit();io.guard('OP_E1007_authorize_call_v1');assert out==io.BASE+'/raw/'+str(slot)
 io.local(out).mkdir(exist_ok=False);started=io.now();status=None;pairs=[];decision=decide(None,[]);source_status='TRANSPORT_ERROR';error_type=error_message=close_error_type=close_error_message=None;entity=partial=header_bytes=response_url=response=None;returned=False;calls=0
 req=urllib.request.Request(url,headers=dict(headers),method='GET')
 try:
  if opener is None:opener=urllib.request.build_opener(NoRedirect(),urllib.request.HTTPSHandler(context=ssl.create_default_context()))
  calls+=1
  try:response=opener.open(req,timeout=10)
  except urllib.error.HTTPError as e:response=e
  status=response.getcode();response_url=response.geturl();pairs=[[k,v]for k,v in response.headers.raw_items()];header_bytes=response.headers.as_bytes()
  if len(header_bytes)>2**20:source_status='HEADER_REPRESENTATION_OVER_CAP';raise ValueError('header representation cap')
  decision=decide(status,pairs)
  if response_url!=url:source_status='REPORTED_URL_MISMATCH'
  elif decision['status']!='HEADER_READY':source_status=decision['status']
  else:
   source_status='READ_ERROR'
   try:body=response.read(40*2**20+1);returned=True
   except http.client.IncompleteRead as e:partial=e.partial;error_type=type(e).__name__;error_message=str(e)
   else:
    if type(body)is not bytes:raise TypeError('body bytes')
    if len(body)>40*2**20:partial=body;source_status='PARTIAL_ENTITY_OVER_CAP'
    elif decision['declared_length']is not None and len(body)!=decision['declared_length']:partial=body;source_status='PARTIAL_ENTITY_LENGTH_MISMATCH'
    else:entity=body;source_status='COMPLETE_ENTITY'
 except(urllib.error.URLError,http.client.HTTPException,OSError,TimeoutError,ValueError,TypeError)as e:error_type=type(e).__name__;error_message=str(e)
 finally:
  if response is not None:
   try:response.close()
   except(OSError,http.client.HTTPException)as e:close_error_type=type(e).__name__;close_error_message=str(e)
 assert calls in [0,1]
 if header_bytes is not None:
  io.local(out+'/headers.bin').open('xb').write(header_bytes)
 if entity is not None:io.local(out+'/entity.bin').open('xb').write(entity)
 if partial is not None:
  assert type(partial)is bytes and len(partial)<=40*2**20+1;io.local(out+'/partial_entity.bin').open('xb').write(partial)
 p=dict(version='E1007_SOURCE_PACKET_V1',slot_index=slot,creator_pid=os.getpid(),parent_pid=os.getppid(),url=url,method='GET',request_headers=headers,started_utc=started,finished_utc=io.now(),logical_open_calls=calls,source_status=source_status,response_status=status,response_url=response_url,header_pairs=pairs,header_decision=decision,header_representation_SHA256=io.sha(out+'/headers.bin')if header_bytes is not None else None,complete_entity_bytes=None if entity is None else len(entity),complete_entity_SHA256=io.sha(out+'/entity.bin')if entity is not None else None,partial_entity_bytes=None if partial is None else len(partial),partial_entity_SHA256=io.sha(out+'/partial_entity.bin')if partial is not None else None,error_type=error_type,error_message=error_message,close_error_type=close_error_type,close_error_message=close_error_message,read_call_returned_bytes=returned,no_redirect_or_link_follow=True,client_metadata_not_wire_trace=True)
 io.write(out+'/packet.json',p);return p
def acquire_all():
 io.permit();g=io.guard('OP_E1007_authorize_call_v1');i=io.read(io.BASE+'/tool_intent.json');assert i['creator_pid']==g['worker_pid']and i['urls']==io.read(io.SOURCE)['urls'];root=io.local(io.BASE+'/raw');assert root.is_dir()and not list(root.iterdir())
 io.write(io.BASE+'/raw/source_started.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),intent_SHA256=io.sha(io.BASE+'/tool_intent.json'),source_code_SHA256=io.sha('tools/E1007_request.py')))
 packets=[]
 for slot in range(2):
  acquire_one(slot,io.BASE+'/raw/'+str(slot));path=io.BASE+'/raw/'+str(slot)+'/packet.json';packets.append(dict(path=path,SHA256=io.sha(path)))
 io.write(io.BASE+'/raw/source_complete.json',dict(utc=io.now(),pid=os.getpid(),parent_pid=os.getppid(),two_predetermined_slots_ended=True,packets=packets,no_retry_or_follow=True));print('E1007 two exact metadata source attempts ended; all available bytes and errors retained privately.')
if __name__=='__main__':acquire_all()
