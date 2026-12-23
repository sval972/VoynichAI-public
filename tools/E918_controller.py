"""New candidate output path. Analysis is nested, never expanded into metadata."""
from pathlib import Path
import sys,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E918_io as io
from tools.E844_io import owned,WORKER
def pack(pairs):
 value={}
 for key,item in pairs:
  if key in value:raise ValueError('duplicate output key')
  value[key]=item
 return value
def main(source,out):
 assert io.local(source).is_relative_to(R/'results/E918/v1/fixtures')and io.local(out).is_relative_to(R/'results/E918/v1')
 io.local(out).mkdir(exist_ok=False);f=io.read(source);actors=[];outputs=[];input_hash=io.sha(source)
 for role in ['producer','reference']:
  dest=out+'/'+role+'.json';stem=out+'/'+role;limit=.15 if f['modes'][role]=='timeout'else 4
  terminal=owned([WORKER,'-I','-S','-B','-X','utf8','tools/E918_worker.py',role,source,dest],stem,limit)
  tp=out+'/'+role+'_terminal.json';io.write(tp,terminal);actors.append(dict(role=role,terminal=tp,output=dest))
  if terminal['returncode']or terminal['timeout']or not terminal['child_ended']or not io.local(dest).is_file():break
  outputs.append(io.read(dest))
 assert all(io.read(x['terminal'])['child_ended']for x in actors)
 if len(outputs)!=2:P0,P1,pred,analysis='PARTIAL_REQUIRED_RETENTION_ACTOR','UNASSESSED',None,None
 elif outputs[0]['status']!=outputs[1]['status']or outputs[0]['result']!=outputs[1]['result']:
  P0,P1,pred,analysis='NOT_READY_ACTOR_DISAGREEMENT','UNASSESSED',None,None
 elif outputs[0]['result']is None:P0,P1,pred,analysis='PASS_SCOPED_PROVENANCE','NOT_READY_CLAIM_CONTRACT',None,None
 else:
  analysis=outputs[0]['result'];P0='PASS_SCOPED_PROVENANCE';P1=analysis['P1'];pred=analysis['prediction_pass']
 assert io.sha(source)==input_hash
 bindings={source:input_hash}
 for path in io.local(out).iterdir():
  if path.is_file():bindings[path.relative_to(R).as_posix()]=io.sha(path.relative_to(R))
 pairs=[('schema_version',1),('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',pred),('analysis',analysis),
  ('limitations',dict(human_semantics_not_independently_certified=True,owned_fixtures_not_source_evidence=True)),
  ('actors',actors),('bindings',bindings),('input_SHA256',input_hash),('controller_pid',os.getpid())]
 if f['collision']=='legacy_keyword':
  try:dict(**dict(human_semantics_not_independently_certified=True),human_semantics_not_independently_certified=True)
  except TypeError as e:
   io.write(out+'/failure.json',dict(code='LEGACY_DUPLICATE_KEYWORD_TYPEERROR',type=type(e).__name__,all_owned_children_ended=True));raise SystemExit(7)
  raise AssertionError('legacy collision not reproduced')
 if f['collision']=='pair_list':pairs.append(('analysis',None))
 try:value=pack(pairs)
 except ValueError:
  io.write(out+'/failure.json',dict(code='DUPLICATE_OUTPUT_KEY_REFUSED',type='ValueError',all_owned_children_ended=True));raise SystemExit(6)
 target=out+'/audit.json';io.write(target,value);assert io.read(target)==value
if __name__=='__main__':main(*sys.argv[1:])
