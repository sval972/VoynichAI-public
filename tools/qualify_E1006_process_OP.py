from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
from tools.E1006_driver import run
from tools.E1006_owned_packets import pair,document
root=io.BASE+'/qualification/process';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def one(name,faults=None,values=None,error_slot=None):
 ps=pair(root+'/'+name+'_input',values=values,error_slot=error_slot);c=root+'/'+name+'.json';io.write(c,dict(packets=ps,faults={}if faults is None else faults));a=run(c,root+'/'+name,True);assert a['all_owned_children_ended'];io.write(root+'/'+name+'_audit.json',a);cases.append(name);return a
a=one('positive');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['complete_selected_metadata_bytes_identical']is True
a=one('empty',values=[document(b'')]);assert a['prediction_pass']is False and a['projection']['document']['decoded_bytes']==0
a=one('unavailable',error_slot=0);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['projection']['document']is None
v=document();v['sha']='0'*40;a=one('contract',values=[v]);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation','decoded_missing','decoded_mutation']:
  a=one(role+'_'+fault,{role:fault});expect='PARTIAL_REQUIRED_METADATA_ACTOR'if fault in ['failure','missing','deadline']else'NOT_READY_ACTOR_DISAGREEMENT';assert a['P0']==expect and a['prediction_pass']is None,(role,fault,a['P0'])
ps=['tools/E1006_driver.py','tools/E1006_worker.py','tools/E1006_io.py','tools/E1006_view.py','tools/E1006_owned_packets.py','tools/qualify_E1006_process_OP.py']
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_source=True,bindings={p:io.sha(p)for p in ps}));print('E1006 full flows and both-position byte/actor faults PASS',len(cases))
