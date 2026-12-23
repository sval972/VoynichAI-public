from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E999_io as io
from tools.E999_ledger_io import equal_complete
from tools.E918_controller import pack

def run(source,out,dest,synthetic=False,owner=io.owned):
 if synthetic:assert all(io.local(p).is_relative_to(R/(io.BASE+'/qualification'))for p in [source,out,dest])
 else:
  io.permit();io.guard('OP_E999_authorize_call_v1');assert source==io.SOURCE and out==io.BASE+'/run'and dest==io.BASE+'/independent_audit.json'and owner is io.owned
 io.local(out).mkdir(exist_ok=False);before=io.sha(source);actors=[];values=[]
 for role in ['producer','reference']:
  stem=out+'/'+role;target=stem+'.json';t=owner([io.WORKER,'-I','-S','-B','-X','utf8','tools/E999_worker.py',role,source,target],stem,20);io.write(stem+'_terminal.json',t);actors.append(dict(role=role,result=target,terminal=stem+'_terminal.json'));assert t['child_ended']
  for label in ['stdout','stderr']:
   item=t[label+'_raw'];assert io.sha(item['path'])==item['sha256']and io.local(item['path']).stat().st_size==item['bytes']
  if t['returncode']or t['timeout']or not io.local(target).exists():break
  v=io.read(target);assert v['role']==role and v['raw_SHA256']==before and v['pid']==t['child_pid']and v['parent_pid']==t['parent_pid'];values.append(v)
 assert io.sha(source)==before;P0='PASS_SCOPED_PROVENANCE';P1='NOT_READY_RETURN_CONTRACT';p=prediction=None;ledgers=None
 if len(values)!=2:P0='PARTIAL_REQUIRED_METADATA_ACTOR';P1='UNASSESSED'
 elif values[0]['status']!=values[1]['status']or values[0]['projection']!=values[1]['projection']:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED'
 else:
  p=values[0]['projection']
  if p is not None:
   assert values[0]['status']=='COMPLETE';paths=[out+'/'+role+'_ledger.jsonl.gz'for role in ['producer','reference']];receipts=[out+'/'+role+'_ledger_complete.json'for role in ['producer','reference']];ledgers=all(io.local(q).is_file()for q in receipts)and equal_complete(*[io.local(q)for q in paths],*[io.read(q)for q in receipts],2**21)
   if ledgers is not True:P0='NOT_READY_ACTOR_DISAGREEMENT';P1='UNASSESSED';p=None
   else:prediction=p['prediction_pass'];P1='NOT_READY_TOOL_OR_SERVICE_ERROR'if prediction is None else'PROPOSED_LITERAL_LOCATOR_ONLY'if prediction else'NO_ELIGIBLE_LITERAL_IN_RETURN'
  else:assert values[0]['status']=='CONTRACT_REFUSAL'
 bindings={source:before};bindings.update({q.relative_to(R).as_posix():io.sha(q.relative_to(R))for q in io.local(out).iterdir()if q.is_file()});raw=io.read(source).get('raw_path')
 if type(raw)is str and io.local(raw).is_file():bindings[raw]=io.sha(raw)
 if not synthetic:
  bindings.update(io.read(io.FREEZE)['bindings']);bindings.update({q:io.sha(q)for q in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/tool_intent.json',io.BASE+'/raw/return_value.json']})
 result=pack([('utc',io.now()),('P0',P0),('P1',P1),('prediction_pass',prediction),('projection',p),('complete_decision_ledger_bytes_identical',ledgers),('actors',actors),('bindings',bindings),('all_owned_children_ended',all(io.read(a['terminal'])['child_ended']for a in actors)),('no_dataset_page_asset_native_or_annotation_admission',True),('shared_managed_source_runtime_JSON_not_independent_document',True)]);io.write(dest,result);assert io.read(dest)==result;return result
if __name__=='__main__':run(*sys.argv[1:],synthetic=True)
