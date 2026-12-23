from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1000_io as io
from tools.E1000_driver import run
p=io.BASE+'/qualification/process';io.local(p).mkdir(parents=True,exist_ok=False)
call={'owned':True};e=dict(index=0,call_args=call,tool_raised=False,started_utc='2026-10-22T00:00:00Z',finished_utc='2026-10-22T00:00:01Z',return_value='owned')
io.write(p+'/raw.json',e);io.write(p+'/original.json','owned');cases=[]
for name,faults in [('success',{})]+[(role+'_'+fault,{role:fault})for role in ['A','B']for fault in ['failure','missing','deadline','disagreement']]:
 config=p+'/'+name+'.json';io.write(config,dict(raw=p+'/raw.json',original=p+'/original.json',call=call,faults=faults));a=run(config,p+'/'+name,True)
 if not faults:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is False and a['complete_metadata_bytes_identical']is True
 elif 'disagreement'in faults.values():assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['complete_metadata_bytes_identical']is False and a['prediction_pass']is None
 else:assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['prediction_pass']is None
 assert a['all_owned_children_ended'];io.write(p+'/'+name+'_audit.json',a);cases.append(name)
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_source_read=True,bindings={p:io.sha(p)for p in ['tools/E1000_worker.py','tools/E1000_driver.py','tools/E1000_io.py','tools/qualify_E1000_process_OP.py']}));print('E1000 separate-process success and both-position failure/missing/deadline/disagreement PASS.')
