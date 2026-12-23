from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
from tools.E844_io import owned,WORKER
from tools.E923_headers import gate as A
from tools.E923_headers_reference import gate as B
from tools.E923_reference import normalize
def terminal_ok(t):return t['returncode']==0 and t['child_ended']and not t['timeout']
def review_capture(root,raw):
 a=io.read(root+'/acquisition.json');assert a['URL']==io.URL
 methods=a['request_methods'];assert methods in [['HEAD'],['HEAD','GET']]
 gates=a['metadata_gates'];assert len(gates)<=len(methods)
 for n,row in enumerate(gates):
  assert row['method']==methods[n];p=io.read(root+'/'+row['method']+'_headers.json');assert row['producer']==A(p)and row['reference']==B(p)
  if n==1:assert gates[0]['producer']==gates[0]['reference']and gates[0]['producer']['eligible']
 if len(methods)==2:assert gates and gates[0]['producer']==gates[0]['reference']and gates[0]['producer']['eligible']
 if any(x['producer']!=x['reference']for x in gates):assert a['stage']=='NOT_READY_METADATA_DISAGREEMENT'and not a['success']
 if a['success']:
  assert methods==['HEAD','GET']and len(gates)==2 and all(x['producer']==x['reference']and x['producer']['eligible']for x in gates)
  assert a['stage']=='ELIGIBLE_HTML_ENTITY'and a['EOF']and a['decoder']==gates[1]['reference']['decoder']
  assert io.local(raw).is_file()and io.local(raw).stat().st_size==a['entity_bytes']==a['retained_entity_bytes']<=io.CAP
  assert io.sha(raw)==a['stream_SHA256']==a['retained_entity_SHA256']
  length=gates[1]['reference']['declared_length'];assert length is None or length==a['entity_bytes']
 else:
  assert a['stage']!='ELIGIBLE_HTML_ENTITY'
  assert a['retained_entity_bytes']==(io.local(raw).stat().st_size if io.local(raw).exists()else 0)
  assert a['retained_entity_SHA256']==(io.sha(raw)if io.local(raw).exists()else None)
 return a
def run(root,raw,out,dest,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [root,raw,out,dest])
 else:io.permit();assert root==io.BASE+'/run/request'and raw==io.RAW
 io.local(out).mkdir(parents=True,exist_ok=False);actors=[];metadata=None;a=review_capture(root,raw);stage=a['stage'];sourcehash=io.sha(raw)if io.local(raw).exists()else None
 if a['success']:
  for role in ['producer','reference']:
   target=out+'/'+role+'.json';cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/E923_extract.py',role,raw,a['decoder'],target]
   t=owner(cmd,out+'/'+role,20);io.write(out+'/'+role+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=out+'/'+role+'_terminal.json'))
   if not terminal_ok(t)or not io.local(target).exists():stage='PARTIAL_EXTRACTION_ACTOR';break
  if stage!='PARTIAL_EXTRACTION_ACTOR':
   envelopes=[]
   for row in actors:
    e=io.read(row['result']);assert e['role']==row['role']and e['source_SHA256']==sourcehash and e['entity_bytes']==a['entity_bytes']and e['decoder']==a['decoder'];envelopes.append(e)
   if envelopes[0]['status']!=envelopes[1]['status']or envelopes[0]['metadata']!=envelopes[1]['metadata']:stage='NOT_READY_METADATA_DISAGREEMENT'
   elif envelopes[0]['status']!='HTML_METADATA':stage='NOT_READY_HTML_CONTRACT'
   else:
    assert envelopes[1]['metadata']==normalize(io.local(raw).read_bytes(),a['decoder']);metadata=envelopes[1]['metadata'];stage='HTML_METADATA_READY'
 assert(io.sha(raw)if io.local(raw).exists()else None)==sourcehash
 bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for folder in [root,out]for p in io.local(folder).rglob('*')if p.is_file()}
 if sourcehash is not None:bindings[raw]=sourcehash
 result=dict(utc=io.now(),controller_pid=os.getpid(),stage=stage,source=io.URL,metadata=metadata,acquisition_summary=dict(methods=a['request_methods'],success=a['success'],metadata_gates=a['metadata_gates'],entity_bytes=a['retained_entity_bytes']),
  actors=actors,bindings=bindings,all_owned_children_ended=all(io.read(x['terminal'])['child_ended']for x in actors))
 io.write(dest,result);assert io.read(dest)==result;return result
def actual():
 io.permit();io.local(io.BASE+'/run').mkdir(parents=True,exist_ok=False)
 cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/E923_request.py'];t=owned(cmd,io.BASE+'/run/request_actor',65);io.write(io.BASE+'/run/request_actor_terminal.json',t)
 if not terminal_ok(t)or not io.local(io.BASE+'/run/request/acquisition.json').exists():
  io.write(io.BASE+'/pre_read_audit.json',dict(utc=io.now(),stage='PARTIAL_REQUEST_ACTOR',source=io.URL,metadata=None,acquisition_summary=None,actors=[],bindings={io.BASE+'/run/request_actor_terminal.json':io.sha(io.BASE+'/run/request_actor_terminal.json')},all_owned_children_ended=t['child_ended']));return
 result=run(io.BASE+'/run/request',io.RAW,io.BASE+'/run/extraction',io.BASE+'/pre_read_audit.json')
 a=io.read(io.BASE+'/run/request/acquisition.json');assert a['pid']==t['child_pid']and a['parent_pid']==os.getpid()and t['command']==cmd
 for row in result['actors']:
  e=io.read(row['terminal']);assert e['parent_pid']==os.getpid()and e['command']==[WORKER,'-I','-S','-B','-X','utf8','tools/E923_extract.py',row['role'],io.RAW,a['decoder'],row['result']]
  for label in ['stdout','stderr']:
   b=e[label+'_raw'];assert io.sha(b['path'])==b['sha256']and io.local(b['path']).stat().st_size==b['bytes']
 assert result['all_owned_children_ended'];print('E923 original bounded acquisition/extraction audit retained, no values displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:run(*sys.argv[1:],synthetic=True)
