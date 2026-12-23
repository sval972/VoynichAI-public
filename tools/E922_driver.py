from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E922_io as io
from tools.E844_io import owned,WORKER
from tools.E922_reference import normalize
from tools.E918_controller import pack
def run(inputs,out,dest,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in list(inputs.values())+[out,dest])
 else:
  io.permit();assert inputs=={k:v['path']for k,v in io.read(io.REG)['sources'].items()}and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'
 io.local(out).mkdir(exist_ok=False);before={k:io.sha(v)for k,v in inputs.items()};actors=[];values=[]
 for role in ['producer','reference']:
  target=out+'/'+role+'.json';t=owner([WORKER,'-I','-S','-B','-X','utf8','tools/E922_worker.py',role,inputs[role],target],out+'/'+role,20)
  io.write(out+'/'+role+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=out+'/'+role+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['source']==inputs[role]and v['source_file_SHA256']==before[role];values.append(v)
 assert {k:io.sha(v)for k,v in inputs.items()}==before
 if len(values)!=2:P0,P1,pred,analysis='PARTIAL_REQUIRED_RETENTION_ACTOR','UNASSESSED',None,None
 elif values[0]['status']!=values[1]['status']or values[0]['analysis']!=values[1]['analysis']:
  P0,P1,pred,analysis='NOT_READY_TECHNICAL_GATE','ACTOR_DISAGREEMENT',None,None
 else:
  analysis=values[1]['analysis'];P0='PASS_SCOPED_PROVENANCE'
  if analysis is None:P1,pred='NOT_READY_SOURCE_CONTRACT',None
  else:
   assert analysis==normalize(io.read(inputs['reference']),'reference');pred=analysis['prediction_pass'];P1='NAMED_EVALUATION_TOOL_POINTER_ONLY'if pred else'NO_ELIGIBLE_UNAMBIGUOUS_NAMED_POINTER'
 bindings={p:io.sha(p)for p in inputs.values()}
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json']:bindings[p]=io.sha(p)
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),('actors',actors),('bindings',bindings),
  ('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in actors)),('limitations',dict(same_HTML_not_independent_documents=True,no_resource_or_GT_TRAIN_admission=True))])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':
 source,out,dest=sys.argv[1:];assert io.local(source).is_relative_to(R/(io.BASE+'/qualification'));run(io.read(source)['inputs'],out,dest,synthetic=True)
