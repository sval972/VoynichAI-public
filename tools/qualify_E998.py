from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E998_io as io
from tools.E998_qualification_helpers import inputs,fresh
from tools.E998_driver import run
from tools.E998_report import qualify as report
from tools.E998_runtime import qualify as runtime
from tools.E998_view import project
from tools.E991_ledger_io import Writer,equal_complete
for path in ['math_qualification.json','input_qualification.json']:assert io.read(io.BASE+'/'+path)['status']=='PASS'
for field,path in [('algorithm_bindings','math_qualification.json'),('code_bindings','input_qualification.json')]:
 for p,h in io.read(io.BASE+'/'+path)[field].items():assert io.sha(p)==h,p
root=io.BASE+'/qualification/core';io.local(root).mkdir(parents=True,exist_ok=False);flows=[]
for kind,want in [('positive',True),('negative',False),('refusal',None),('nonpass',None)]:
 folder=root+'/full_'+kind;c,src,out,dest=inputs(folder,kind);fresh(c,folder+'/entry');a=io.read(dest);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is want and a['all_owned_children_ended'];assert a['complete_numeric_ledger_bytes_identical']is(None if kind in ['refusal','nonpass']else True);assert len(project(a))<=4096;flows.append(kind)
folder=root+'/censor';c,src,out,dest=inputs(folder)
def censored(command,stem,timeout):return io.owned(command+['--owned-censor'],stem,timeout)
a=run(src,out,dest,True,censored);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='FORMAL_LANGUAGE_ANALYSIS_CENSORED'and a['prediction_pass']is None and a['projection']is None and a['all_owned_children_ended']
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
ledger=root+'/ledger';io.local(ledger).mkdir();paths=[];receipts=[]
for label in ['a','b']:
 p=io.local(ledger+'/'+label+'.gz');w=Writer(p,1000);w.add(dict(owned=True));paths.append(p);receipts.append(w.receipt())
assert equal_complete(*paths,*receipts,1000)and not equal_complete(paths[0],io.local(ledger+'/MISSING'),*receipts,1000)and not equal_complete(*paths,*receipts,1);paths[1].write_bytes(paths[1].read_bytes()+b'X');assert not equal_complete(*paths,*receipts,1000)
tiny=Writer(io.local(ledger+'/tiny.gz'),1)
try:tiny.add(dict(owned=True))
except ValueError:pass
else:raise AssertionError('logical ledger censor')
finally:tiny.close()
try:project(dict(P0='PASS_SCOPED_PROVENANCE',P1='x'*5000,prediction_pass=None,projection=None))
except ValueError:pass
else:raise AssertionError('overcap view')
io.write(io.BASE+'/qualification.json',dict(status='PASS',fresh_full_outer_flows=flows,owned_complete_frame_censor_is_None_not_false_zero=True,real_both_position_partial_controls=partials,real_disagreement_controls=disagreements,full_ledger_bytes_missing_mutation_and_logical_cap_refusal=True,bounded_view_and_overcap_refusal=True,report_qualification=report(),runtime_qualification=runtime(),all_owned_children_ended=True,no_actual_old_control_or_native_input_decoded=True))
print('E998 owned reference-only/inclusion/refusal/censor/fault/disagreement/complete-ledger/report/runtime checks PASS, actual control unopened.')
