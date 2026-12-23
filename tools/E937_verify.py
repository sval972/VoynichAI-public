from tools import E937_io as io
from tools.E844_io import WORKER
from tools.E937_reference import normalize
from email.message import Message
import hashlib
def acquisition(folder,source):
 a=io.read(folder+'/acquisition.json');t=io.read(folder+'/request_terminal.json')
 assert t['returncode']==0 and not t['timeout']and t['child_ended']and t['child_pid']==a['pid']and t['parent_pid']==a['parent_pid']
 assert t['command']==[WORKER,'-I','-S','-B','-X','utf8','tools/E937_request.py']and a['request_attempts']==1 and a['URL']==io.read(io.REG)['URL']
 b=io.local(source).read_bytes()if io.local(source).exists()else None;h=hashlib.sha256(b).hexdigest()if b is not None else None
 assert a['retained_entity_bytes']==(len(b)if b is not None else 0)and a['retained_entity_SHA256']==h
 if a['success']:
  assert b is not None and len(b)<=2*2**20 and a['EOF']and a['stream_SHA256']==h and a['entity_bytes']==len(b)
  headers=io.read(folder+'/response_headers.json');assert headers['status']==a['status']==200 and headers['resolved_url']==a['resolved_url']==a['URL']
  m=Message()
  for k,v in headers['headers']:m[k]=v
  assert m.get_content_type()=='text/html'and m.get_content_charset()in [None,'utf-8','UTF-8']and m.get('Content-Encoding','identity').casefold()in ['','identity']
  lengths=m.get_all('Content-Length',[]);assert len(lengths)<=1
  if lengths:assert lengths[0].isascii()and lengths[0].isdigit()and int(lengths[0])==len(b)
 return dict(eligible=a['success'],retained_bytes=a['retained_entity_bytes'],retained_SHA256=h)
def extraction(source,out):
 s=io.read(out+'/summary.json');assert s['source']==source and s['source_SHA256']==io.sha(source)and s['all_owned_children_ended']
 rows=[];allok=True
 for actor in s['actors']:
  role=actor['role'];t=io.read(actor['terminal']);expected=[WORKER,'-I','-S','-B','-X','utf8','tools/E937_extract.py',role,source,actor['result']]
  fault=s.get('qualification_fault')
  if fault:
   assert io.local(source).is_relative_to(io.local(io.BASE+'/qualification'))and io.local(out).is_relative_to(io.local(io.BASE+'/qualification'))and fault['role']in ['producer','reference']and fault['kind']in ['failure','missing','deadline']
   if role==fault['role']:expected=[WORKER,'-I','-S','-B','-X','utf8','tools/E937_control_worker.py',fault['kind']]
  assert t['command']==expected and t['parent_pid']==s['controller_pid']and t['child_ended']
  for label in ['stdout','stderr']:
   raw=t[label+'_raw'];assert io.sha(raw['path'])==raw['sha256']and io.local(raw['path']).stat().st_size==raw['bytes']
  if t['returncode']or t['timeout']or not io.local(actor['result']).exists():allok=False;break
  row=io.read(actor['result']);assert row['role']==role and row['pid']==t['child_pid']and row['parent_pid']==t['parent_pid']and row['source_SHA256']==io.sha(source)and row['entity_bytes']==io.local(source).stat().st_size;rows.append(row)
 if not allok or len(rows)!=2:return dict(stage='PARTIAL_REQUIRED_EXTRACTION_ACTOR',metadata=None,all_owned_children_ended=True)
 assert [r['role']for r in rows]==['producer','reference']
 if rows[0]['status']!=rows[1]['status']or rows[0]['metadata']!=rows[1]['metadata']:return dict(stage='NOT_READY_METADATA_DISAGREEMENT',metadata=None,all_owned_children_ended=True)
 try:expected=normalize(io.local(source).read_bytes());ready=True
 except(ValueError,TypeError,UnicodeError,OverflowError,RecursionError):expected=None;ready=False
 assert rows[1]['metadata']==expected and rows[1]['status']==('HTML_METADATA'if ready else'NOT_READY_CONTRACT')
 return dict(stage='HTML_METADATA_READY'if ready else'NOT_READY_HTML_CONTRACT',metadata=expected,all_owned_children_ended=True)
