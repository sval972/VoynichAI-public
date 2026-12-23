from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E1007_driver import run
from tools.E1007_owned_packets import pair,archive
root=io.BASE+'/qualification/process';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def one(name,faults=None,bodies=None,error_slot=None,wrong=False):
 ps,pins=pair(root+'/'+name+'_input',bodies,error_slot)
 if wrong:pins[0]['blob_SHA1']='0'*40
 c=root+'/'+name+'.json';io.write(c,dict(packets=ps,owned_pins=pins,faults={}if faults is None else faults));a=run(c,root+'/'+name,True);assert a['all_owned_children_ended'];io.write(root+'/'+name+'_audit.json',a);cases.append(name);return a
a=one('positive');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['complete_directory_ledgers_identical']is True
a=one('empty',bodies=[archive([]),archive([])]);assert a['prediction_pass']is True and all(s['directory']['directory_member_count']==0 for s in a['projection']['archive_slots'])
a=one('unavailable',error_slot=0);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['projection']['archive_slots'][0]['directory']is None and a['complete_directory_ledgers_identical']is None
a=one('negative',wrong=True);assert a['prediction_pass']is False and a['projection']['archive_slots'][0]['directory']is None
a=one('contract',bodies=[b'not a ZIP',archive()]);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation','ledger_missing','ledger_mutation','receipt_missing','receipt_mutation','ledger_cap']:
  a=one(role+'_'+fault,{role:fault});expect='PARTIAL_REQUIRED_METADATA_ACTOR'if fault in ['failure','missing','deadline']else'NOT_READY_ACTOR_DISAGREEMENT';assert a['P0']==expect and a['prediction_pass']is None,(role,fault,a['P0'])
a=one('both_ledger_caps',{'A':'ledger_cap','B':'ledger_cap'});assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
paths=['tools/E1007_driver.py','tools/E1007_worker.py','tools/E1007_io.py','tools/E1007_view.py','tools/E1007_owned_packets.py','tools/E991_ledger_io.py','tools/qualify_E1007_process_OP.py']
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_source=True,bindings={p:io.sha(p)for p in paths}));print('E1007 complete flows and both-position actor/metadata/ledger/receipt faults PASS',len(cases))
