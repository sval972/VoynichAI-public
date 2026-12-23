from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
from tools.E1001_driver import run
folder=io.BASE+'/qualification/process';io.local(folder).mkdir(parents=True,exist_ok=False);r=io.read(io.REG);cases=[]
for name,faults in [('complete',{})]+[(role+'_'+fault,{role:fault})for role in ['A','B']for fault in ['failure','missing','deadline','censor','projection','ledger_missing','ledger_mutation']]:
 config=folder+'/'+name+'.json';io.write(config,dict(length=2,caps=r['caps'],faults=faults));a=run(config,folder+'/'+name,True)
 if not faults:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['complete_count_ledger_bytes_identical']is True and a['prediction_pass']is False and a['projection']['final_counts']['both']==289
 elif 'censor'in faults.values():assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='EXACT_LENGTH_COUNT_CENSORED'and a['prediction_pass']is None and a['projection']is None
 elif any(f in faults.values()for f in ['failure','missing','deadline']):assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None
 else:assert a['P0']=='NOT_READY_ACTOR_OR_LEDGER_DISAGREEMENT'and a['prediction_pass']is None
 assert a['all_owned_children_ended'];io.write(folder+'/'+name+'_audit.json',a);cases.append(name)
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_control_input=True,bindings={p:io.sha(p)for p in ['tools/E1001_worker.py','tools/E1001_driver.py','tools/E1001_io.py','tools/qualify_E1001_process_OP.py']}));print('E1001 owned full flow and both-position faults/censor/projection/complete-ledger controls PASS.')
