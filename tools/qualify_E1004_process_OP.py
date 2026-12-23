from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1004_io as io
from tools.E1004_driver import run
from tools.E1004_owned_packets import pair,defaults
root=io.BASE+'/qualification/process';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def one(name,faults=None,values=None,error_slot=None):
 paths=pair(root+'/'+name+'_input',values=values,error_slot=error_slot);config=root+'/'+name+'.json';io.write(config,dict(packets=paths,faults={}if faults is None else faults));a=run(config,root+'/'+name,True);assert a['all_owned_children_ended'];io.write(root+'/'+name+'_audit.json',a);cases.append(name);return a
a=one('positive');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['complete_selected_metadata_bytes_identical']is True
v=defaults();v[0]['sha']='c'*40;a=one('negative',values=v);assert a['prediction_pass']is False
a=one('unavailable',error_slot=0);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['projection']['commit_identity']is None
v=defaults();v[0]['tree']=None;a=one('contract',values=v);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation']:
  a=one(role+'_'+fault,{role:fault});expected='PARTIAL_REQUIRED_METADATA_ACTOR'if fault in ['failure','missing','deadline']else'NOT_READY_ACTOR_DISAGREEMENT';assert a['P0']==expected and a['prediction_pass']is None
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_source_requests=True,bindings={p:io.sha(p)for p in ['tools/E1004_driver.py','tools/E1004_worker.py','tools/E1004_io.py','tools/E1004_view.py','tools/E1004_owned_packets.py','tools/qualify_E1004_process_OP.py']}));print('E1004 fresh singleton full flows and both-position actor/metadata fault controls PASS.')
