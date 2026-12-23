from pathlib import Path
import sys,os,datetime,math
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E939_io as io
from tools.E939_headers import gate as A
from tools.E939_headers_reference import gate as B
from tools.E939_reference import normalize
from tools.E844_io import owned,WORKER
from tools.E918_controller import pack
def review(root,raw):
 a=io.read(root+'/acquisition.json');assert a['URL']==io.URL and type(a['GET_attempts'])is int and a['GET_attempts']==1 and a['entity_path']==raw and type(a['success'])is bool and type(a['EOF'])is bool and type(a['pid'])is int and type(a['parent_pid'])is int and type(a['retained_entity_bytes'])is int
 dates=[]
 for field in ['utc','finished_utc']:
  assert type(a[field])is str;d=datetime.datetime.fromisoformat(a[field].replace('Z','+00:00'));assert d.tzinfo is not None and d.utcoffset()==datetime.timedelta(0);dates.append(d)
 assert dates[1]>=dates[0]and type(a['seconds'])in [int,float]and math.isfinite(a['seconds'])and a['seconds']>=0
 gates=a['metadata_gates']
 if gates is not None:
  p=io.read(root+'/response_headers.json');assert gates['producer']==A(p)and gates['reference']==B(p)
 if a['success']:
  assert a['stage']=='JSON_ENTITY_READY'and a['EOF']and gates is not None and gates['producer']==gates['reference']and gates['reference']['eligible']
  assert io.local(raw).is_file()and io.local(raw).stat().st_size==a['entity_bytes']==a['retained_entity_bytes']<=io.CAP
  assert io.sha(raw)==a['stream_SHA256']==a['retained_entity_SHA256'];length=gates['reference']['declared_length'];assert length is None or length==a['entity_bytes']
 else:
  assert a['stage']!='JSON_ENTITY_READY'and a['retained_entity_bytes']==(io.local(raw).stat().st_size if io.local(raw).exists()else 0)and a['retained_entity_SHA256']==(io.sha(raw)if io.local(raw).exists()else None)
 return a
def run(root,raw,out,dest,synthetic=False,owner=owned,fault_role='',fault_kind=''):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [root,raw,out,dest])
 else:io.permit();assert root==io.BASE+'/run/request'and raw==io.RAW and out==io.BASE+'/run/metadata'and dest==io.BASE+'/independent_audit.json'and not fault_role
 io.local(out).mkdir(parents=True,exist_ok=False);a=review(root,raw);actors=[];outputs=[];metadata=None;h=io.sha(raw)if io.local(raw).exists()else None;pred=None;P0='PASS_SCOPED_PROVENANCE';P1=a['stage']
 if P1=='NOT_READY_HEADER_DISAGREEMENT':P0='NOT_READY_TECHNICAL_GATE'
 if a['success']:
  for role in ['producer','reference']:
   target=out+'/'+role+'.json';stem=out+'/'+role;command=[WORKER,'-I','-S','-B','-X','utf8','tools/E939_worker.py',role,raw,target];limit=20
   if role==fault_role:
    assert synthetic and fault_kind in ['failure','missing','deadline'];command=[WORKER,'-I','-S','-B','-X','utf8','tools/E939_control_worker.py',fault_kind];limit=.1 if fault_kind=='deadline'else 20
   t=owner(command,stem,limit);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'))
   if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
   value=io.read(target);assert value['pid']==t['child_pid']and value['parent_pid']==t['parent_pid']and value['role']==role;outputs.append(value)
  if len(outputs)!=2:P0='PARTIAL_REQUIRED_RETENTION_ACTOR';P1='UNASSESSED'
  else:
   x,y=outputs;assert x['role']=='producer'and y['role']=='reference'and x['raw_SHA256']==y['raw_SHA256']==h and x['entity_bytes']==y['entity_bytes']==a['entity_bytes']
   if x['status']!=y['status']or x['metadata']!=y['metadata']:P0='NOT_READY_TECHNICAL_GATE';P1='METADATA_DISAGREEMENT'
   elif x['metadata']is None:P1='NOT_READY_SOURCE_CONTRACT'
   else:
    metadata=x['metadata'];assert metadata==normalize(io.local(raw).read_bytes());pred=metadata['prediction_pass'];P1=metadata['P1']
 assert(io.sha(raw)if io.local(raw).exists()else None)==h
 bindings={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for folder in [root,out]for p in io.local(folder).rglob('*')if p.is_file()}
 if h is not None:bindings[raw]=h
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/run/request_actor_terminal.json']:bindings[p]=io.sha(p)
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('metadata',metadata),('acquisition_summary',dict(GET_attempts=a['GET_attempts'],stage=a['stage'],success=a['success'],retained_entity_bytes=a['retained_entity_bytes'],metadata_gates=a['metadata_gates'])),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('limitations',dict(catalogue_not_paper_identity_content_or_GT=True,source_not_independent_witnesses=True,parsed_headers_not_wire_octets=True))])
 io.write(dest,value);assert io.read(dest)==value;return value
def request_partial(root,raw,dest,terminal):
 paths=[p for p in io.local(root).rglob('*')if p.is_file()];b={p.relative_to(R).as_posix():io.sha(p.relative_to(R))for p in paths}
 if io.local(raw).exists():b[raw]=io.sha(raw)
 value=pack([('utc',io.now()),('P0','PARTIAL_REQUIRED_REQUEST_ACTOR'),('P1','UNASSESSED'),('prediction_pass',None),('metadata',None),('actors',[]),('acquisition_summary',None),('bindings',b),('all_owned_children_ended',terminal['child_ended'])]);io.write(dest,value);assert io.read(dest)==value;return value
def actual():
 io.permit();io.local(io.BASE+'/run').mkdir(parents=True,exist_ok=False);cmd=[WORKER,'-I','-S','-B','-X','utf8','tools/E939_request.py'];t=owned(cmd,io.BASE+'/run/request_actor',40);io.write(io.BASE+'/run/request_actor_terminal.json',t)
 if t['returncode']or t['timeout']or not t['child_ended']or not io.local(io.BASE+'/run/request/acquisition.json').exists():
  request_partial(io.BASE+'/run',io.RAW,io.BASE+'/independent_audit.json',t);return
 a=review(io.BASE+'/run/request',io.RAW);assert a['pid']==t['child_pid']and a['parent_pid']==os.getpid()and t['command']==cmd
 run(io.BASE+'/run/request',io.RAW,io.BASE+'/run/metadata',io.BASE+'/independent_audit.json');print('E939 original complete request-metadata-final audit retained, no body values displayed.')
if __name__=='__main__':
 if len(sys.argv)==1:actual()
 else:run(*sys.argv[1:],synthetic=True)
