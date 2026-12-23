from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1008_io as io
from tools.E1008_driver import run
from tools.E1008_owned_inputs import bind,rows
root=io.BASE+'/qualification/process';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def one(name,faults=None,records=None,contract=False,input_fault=None):
 ds,counts=bind(root+'/'+name+'_input',records)
 if contract:counts=[0,0]
 if input_fault:
  role,kind=input_fault
  if kind=='missing':io.local(ds[role]['path']).unlink()
  else:
   with io.local(ds[role]['path']).open('ab')as f:f.write(b'owned mutation')
 c=root+'/'+name+'.json';io.write(c,dict(inputs=ds,expected_counts=counts,faults={}if faults is None else faults));a=run(c,root+'/'+name,True);assert a['all_owned_children_ended'];io.write(root+'/'+name+'_audit.json',a);cases.append(name);return a
a=one('positive');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['complete_pairing_ledgers_identical']is True
a=one('empty',records=[]);assert a['prediction_pass']is False and a['projection']['input_rows_by_slot']==[0,0]
a=one('contract',contract=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation','ledger_missing','ledger_mutation','receipt_missing','receipt_mutation','ledger_cap']:
  a=one(role+'_'+fault,{role:fault});expect='PARTIAL_REQUIRED_METADATA_ACTOR'if fault in ['failure','missing','deadline']else'NOT_READY_ACTOR_DISAGREEMENT';assert a['P0']==expect and a['prediction_pass']is None,(role,fault,a['P0'])
 for kind in ['missing','mutation']:
  a=one(role+'_input_'+kind,input_fault=(role,kind));assert a['P0']=='NOT_READY_ACTOR_DISAGREEMENT'and a['prediction_pass']is None
a=one('both_ledger_caps',{'A':'ledger_cap','B':'ledger_cap'});assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
paths=['tools/E1008_driver.py','tools/E1008_worker.py','tools/E1008_io.py','tools/E1008_view.py','tools/E1008_owned_inputs.py','tools/E991_ledger_io.py','tools/qualify_E1008_process_OP.py']
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_cached_source_decoding=True,bindings={p:io.sha(p)for p in paths}));print('E1008 full cached flows and both-position actor/metadata/ledger/receipt/input faults PASS',len(cases))
