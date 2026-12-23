from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E917_io as io
from tools.E844_io import owned,WORKER
from tools.E917_claims_reference import check
io.permit();io.guard('OP_E917_window_v1');io.guard('OP_E917_reading_return_v1')
a=io.read(io.BASE+'/window_audit.json');v=io.read(io.BASE+'/reading/return.json')
assert v['status']=='COMPLETE_WINDOW'and v['intent_SHA256']==io.sha(io.BASE+'/reading/intent.json')
assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']
for p,h in a['bindings'].items():assert io.sha(p)==h,p
source=io.BASE+'/claims.json';windowfile=io.BASE+'/claim_window.json'
io.write(windowfile,a['projection']if a['projection']is not None else dict(window='',tool_raised=True))
io.local(io.BASE+'/claims_run').mkdir(exist_ok=False);processes=[];outputs=[]
for role in ['producer','reference']:
 dest=io.BASE+'/claims_run/'+role+'.json'
 s=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E917_claim_worker.py',role,source,windowfile,dest],io.BASE+'/claims_run/'+role,20)
 io.write(io.BASE+'/claims_run/'+role+'_terminal.json',s);processes.append(s)
 if not s['child_ended']or s['timeout']or s['returncode']or not io.local(dest).is_file():break
 outputs.append(io.read(dest))
bindings=dict(a['bindings'])
for p in [io.BASE+'/window_audit.json',io.BASE+'/reading/intent.json',io.BASE+'/reading/return.json',io.BASE+'/reading/projection.txt',source,windowfile]:bindings[p]=io.sha(p)
for p in io.local(io.BASE+'/claims_run').iterdir():
 if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
if len(outputs)!=2:
 result=dict(P0='PARTIAL_REQUIRED_RETENTION_ACTOR',P1='UNASSESSED',prediction_pass=None)
else:
 x,y=outputs;assert x['role']=='producer'and y['role']=='reference'
 assert x['claims_SHA256']==y['claims_SHA256']==io.sha(source)and x['window_SHA256']==y['window_SHA256']==io.sha(windowfile)
 assert x['result']==y['result']and x['status']==y['status']
 if x['result']is None:result=dict(P0='PASS_SCOPED_PROVENANCE',P1='NOT_READY_CLAIM_CONTRACT',prediction_pass=None)
 else:
  p=io.read(windowfile);assert x['result']==check(io.read(source),p['window'],p['tool_raised'])
  result=dict(P0='PASS_SCOPED_PROVENANCE',**x['result'])
io.write(io.BASE+'/independent_audit.json',dict(utc=io.now(),**result,bindings=bindings,window_audit_SHA256=io.sha(io.BASE+'/window_audit.json'),
 processes=processes,all_owned_children_ended=all(x['child_ended']for x in processes),
 human_semantics_not_independently_certified=True,one_managed_open_not_HTTP_wire_or_independent_source=True))
print('E917 original claim-span audit retained; no source text displayed.')
