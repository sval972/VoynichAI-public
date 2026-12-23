from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E947_io as io
from tools.E844_io import owned,WORKER
from tools.E918_controller import pack
def run(source,out,dest,synthetic=False,owner=owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:assert source==io.BASE+'/raw/0.json'and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json';io.permit()
 io.local(out).mkdir(exist_ok=False);processes=[];outputs=[];source_hash=io.sha(source)
 for role in ['producer','reference']:
  target=out+'/'+role+'.json';stem=out+'/'+role
  t=owner([WORKER,'-I','-S','-B','-X','utf8','tools/E947_worker.py',role,source,target],stem,20)
  io.write(stem+'_terminal.json',t);processes.append(dict(role=role,terminal=stem+'_terminal.json'))
  if t['returncode']or t['timeout']or not t['child_ended']or not io.local(target).exists():break
  outputs.append(io.read(target))
 assert io.sha(source)==source_hash
 if len(outputs)!=2:P0,P1,pred,proj='PARTIAL_REQUIRED_RETENTION_ACTOR','UNASSESSED',None,None
 else:
  p,q=outputs;assert p['role']=='producer'and q['role']=='reference'and p['raw_SHA256']==q['raw_SHA256']==source_hash
  if p['status']!=q['status']or p['projection']!=q['projection']:P0,P1,pred,proj='NOT_READY_ACTOR_DISAGREEMENT','UNASSESSED',None,None
  else:
   proj=p['projection'];P0='PASS_SCOPED_PROVENANCE';pred=proj['prediction_pass']if proj is not None else None
   P1='NOT_READY_CONTRACT'if proj is None else'SOURCE_TOOL_EXCEPTION'if proj['tool_raised']else'LITERAL_AUTHOR_TITLE_COVERAGE_ONLY'if proj['prediction_pass']else'LITERALS_NOT_BOTH_PRESENT'
 bindings={source:source_hash}
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings'])
  for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json']:bindings[p]=io.sha(p)
 for p in io.local(out).iterdir():
  if p.is_file():bindings[p.relative_to(R).as_posix()]=io.sha(p.relative_to(R))
 value=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('projection',proj),('bindings',bindings),('processes',processes),
  ('all_owned_children_ended',all(io.read(x['terminal'])['child_ended']for x in processes)),
  ('limitations',dict(serialized_wrapper_not_HTTP_entity_or_independent_witness=True,managed_excerpt_not_complete_PDF_or_historical_authentication=True,no_native_dataset_or_model_admission=True))])
 io.write(dest,value);assert io.read(dest)==value;return value
if __name__=='__main__':run(*sys.argv[1:],synthetic=True)
