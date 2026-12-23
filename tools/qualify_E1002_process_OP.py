from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1002_io as io
from tools.E1002_driver import run
folder=io.BASE+'/qualification/process';io.local(folder).mkdir(parents=True,exist_ok=False);call={'owned':True};e=dict(index=0,call_args=call,tool_raised=False,started_utc='2026-10-22T00:00:00Z',finished_utc='2026-10-22T00:00:01Z',return_value='owned')
io.write(folder+'/raw.json',e);io.write(folder+'/original.json','owned');cases=[]
for name,faults in [('complete',{})]+[(role+'_'+fault,{role:fault})for role in ['A','B']for fault in ['failure','missing','deadline','disagreement']]:
 config=folder+'/'+name+'.json';io.write(config,dict(raw=folder+'/raw.json',original=folder+'/original.json',call=call,faults=faults));a=run(config,folder+'/'+name,True)
 if not faults:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']['window']=='owned'and a['complete_window_and_metadata_identical']is True
 elif 'disagreement'in faults.values():assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['projection']is None
 else:assert a['P0']=='PARTIAL_REQUIRED_METADATA_ACTOR'and a['projection']is None
 assert a['all_owned_children_ended']and a['prediction_pass']is None;io.write(folder+'/'+name+'_audit.json',a);cases.append(name)
for name,override in [('service',{'isError':True,'content':[{'type':'text','text':'private'}]}),('whole view refusal','𝄞'*4096)]:
 raw=folder+'/'+name.replace(' ','_')+'_raw.json';original=folder+'/'+name.replace(' ','_')+'_original.json';config=folder+'/'+name.replace(' ','_')+'_config.json';io.write(raw,dict(e,return_value=override));io.write(original,override);io.write(config,dict(raw=raw,original=original,call=call));a=run(config,folder+'/'+name.replace(' ','_'),True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']==('SOURCE_UNAVAILABLE_TECHNICAL'if name=='service'else'NOT_READY_DOCUMENT_CONTRACT');io.write(folder+'/'+name.replace(' ','_')+'_audit.json',a);cases.append(name)
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_external_return=True,bindings={p:io.sha(p)for p in ['tools/E1002_io.py','tools/E1002_worker.py','tools/E1002_driver.py','tools/qualify_E1002_process_OP.py']}));print('E1002 owned full documentary flow and both-position fault/error/whole-view refusal controls PASS.')
