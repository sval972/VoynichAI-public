from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E996_io as io
from tools.E996_qualification_helpers import inputs,fresh
from tools.E996_driver import run
from tools.E996_report import qualify as report
from tools.E996_runtime import qualify as runtime
from tools.E996_view import project
old=io.read('results/E995/v1/qualification.json');math=io.read('results/E995/v1/math_qualification.json');assert old['status']==math['status']=='PASS'and math['teacher_questions']==94080
for p,h in io.read(io.REG)['unchanged_qualified_scientific_bindings'].items():assert io.sha(p)==h,p
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);flows=[]
for kind,want in [('positive',True),('negative',False),('baseline',False),('mixed',False),('refusal',None),('nonpass',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert a['complete_numeric_ledger_bytes_identical']is(None if kind in ['refusal','nonpass']else True);assert len(project(a))<=4096;flows.append(kind)
partials=[]
for role in ['producer','reference']:
 for kind,code,limit in [('failure','raise SystemExit(7)',20),('missing','pass',20),('deadline','import time;time.sleep(10)',.1)]:
  folder=root+'/partial_'+role+'_'+kind;c,src,out,dest=inputs(folder)
  def owner(command,stem,timeout):return io.owned([io.WORKER,'-I','-S','-B','-c',code],stem,limit)if command[7]==role else io.owned(command,stem,timeout)
  a=run(src,out,dest,True,owner);assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None and a['all_owned_children_ended'];partials.append(role+'_'+kind)
disagreements=[]
for kind in ['projection','ledger','missing_receipt']:
 folder=root+'/disagreement_'+kind;c,src,out,dest=inputs(folder)
 def changed(command,stem,timeout):
  t=io.owned(command,stem,timeout)
  if command[7]=='producer':
   if kind=='projection':r=io.read(command[-1]);r['projection']['P1']='OWNED_DIFFERENT';io.local(command[-1]).write_text(json.dumps(r),encoding='utf8')
   elif kind=='ledger':p=io.local(stem+'_ledger.jsonl.gz');p.write_bytes(p.read_bytes()+b'X')
   else:io.local(stem+'_ledger_complete.json').rename(io.local(stem+'_withheld_owned_receipt.json'))
  return t
 a=run(src,out,dest,True,changed);assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None;disagreements.append(kind)
try:project(dict(P0='PASS_SCOPED_PROVENANCE',P1='x'*5000,prediction_pass=None,projection=None))
except ValueError:pass
else:raise AssertionError('overcap view')
io.write(io.BASE+'/qualification.json',dict(status='PASS',fresh_full_outer_flows=flows,real_both_position_partial_controls=partials,real_disagreement_controls=disagreements,original_scientific_qualification_reused_not_rerun=dict(path='results/E995/v1/qualification.json',SHA256=io.sha('results/E995/v1/qualification.json')),original_math_qualification_reused_not_rerun=dict(path='results/E995/v1/math_qualification.json',SHA256=io.sha('results/E995/v1/math_qualification.json')),report_qualification=report(),runtime_qualification=runtime(),bounded_views_and_overcap_refusal=True,all_owned_children_ended=True,no_actual_native_resource_cache_decoding=True))
print('E996 fresh outer/reader-fault/disagreement/report/runtime checks PASS; unchanged scientific qualification reused explicitly.')
