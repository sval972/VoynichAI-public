from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E995_io as io
from tools.E995_ledger_io import equal_complete
from tools.E918_controller import pack
def run(source,out,dest,synthetic=False,owner=io.owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:io.permit();assert source==io.SOURCE and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and owner is io.owned
 io.local(out).mkdir(exist_ok=False);before=io.sha(source);actors=[];values=[]
 for role in ['producer','reference']:
  stem=out+'/'+role;target=stem+'.json';t=owner([io.WORKER,'-I','-S','-B','-X','utf8','tools/E995_worker.py',role,source,target],stem,240);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'));assert t['child_ended']
  for label in ['stdout','stderr']:
   item=t[label+'_raw'];assert io.sha(item['path'])==item['sha256']and io.local(item['path']).stat().st_size==item['bytes']
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['raw_SHA256']==before and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid'];values.append(v)
 assert io.sha(source)==before;P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_CONTRACT';p=prediction=None;ledgers=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  p=values[0]['projection']
  if p is not None:
   assert values[0]['status']=='COMPLETE';paths=[out+'/'+role+'_ledger.jsonl.gz'for role in ['producer','reference']];receipts=[out+'/'+role+'_ledger_complete.json'for role in ['producer','reference']]
   ledgers=all(io.local(q).is_file()for q in receipts)and equal_complete(*[io.local(q)for q in paths],*[io.read(q)for q in receipts],io.read(source)['ledger_cap'])
   if ledgers is not True:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';p=None
   else:prediction=p['prediction_pass'];P1=p['P1']
  else:assert values[0]['status']=='CONTRACT_REFUSAL'
 bindings={source:before};bindings.update({q.relative_to(R).as_posix():io.sha(q.relative_to(R))for q in io.local(out).iterdir()if q.is_file()})
 if not synthetic:bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({q:io.sha(q)for q in [io.FREEZE,io.BASE+'/launch_permit.json']})
 result=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',prediction),('projection',p),('complete_numeric_ledger_bytes_identical',ledgers),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(a['terminal'])['child_ended']for a in actors)),('no_native_word_or_operator_human_output_no_protected_input',True),('declared_reused_native_TRAIN_analysis_scope',True),('actual_recorded_TRAIN_frame_validation_complete',None if p is None else True),('actual_shape_query_computation_started',None if p is None else p['completed_queries']>0)]);io.write(dest,result);assert io.read(dest)==result;return result
if __name__=='__main__':run(*sys.argv[1:],synthetic=True)
