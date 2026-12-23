from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E1010_driver import run
from tools.E1010_owned_inputs import bind
from tools.E1010_owned_PNG import make
root=io.BASE+'/qualification/process';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def one(name,faults=None,contract=False,**kwargs):
 p=bind(root+'/'+name+'_input',**kwargs)
 if contract:p['archives'][0]['SHA256']='0'*64
 config=root+'/'+name+'.json';io.write(config,dict(problem=p,faults={}if faults is None else faults));a=run(config,root+'/'+name,True);assert a['all_owned_children_ended'];io.write(root+'/'+name+'_audit.json',a);cases.append(name);return a
a=one('positive');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['secondary_format_prediction_pass']is True and a['all16_full_member_files_identical']is True and a['full_document_admitted_for_single_reading']is True and len(a['native_children'])==16
bad=make()[:-1]+bytes([make()[-1]^1]);a=one('PNG_negative',PNG=[bad]+[make()for _ in range(7)]);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['secondary_format_prediction_pass']is False
a=one('document_ineligible',documents=[b'X'*3073]+[b'Owned\n'for _ in range(7)]);assert a['prediction_pass']is True and a['secondary_format_prediction_pass']is None and a['full_document_admitted_for_single_reading']is False
a=one('contract',contract=True);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None and a['complete_member_manifests_identical']is None and a['full_document_admitted_for_single_reading']is False
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation','ledger_missing','ledger_mutation','receipt_missing','receipt_mutation','file_missing','file_mutation','document_missing','document_mutation','ledger_cap']:
  a=one(role+'_'+fault,{role:fault});expected='PARTIAL_REQUIRED_METADATA_ACTOR'if fault in ['failure','missing','deadline']else'NOT_READY_ACTOR_DISAGREEMENT';assert a['P0']==expected and a['prediction_pass']is None and a['full_document_admitted_for_single_reading']is False,(role,fault,a['P0'])
a=one('both_ledger_caps',{'A':'ledger_cap','B':'ledger_cap'});assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
paths=['tools/E1010_driver.py','tools/E1010_worker.py','tools/E1010_view.py','tools/E1010_io.py','tools/E1010_owned_inputs.py','tools/E1010_process_tree_v2.py','tools/E991_ledger_io.py','tools/qualify_E1010_process_OP.py'];io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_selected_name_or_member_decoding=True,full_native_PID_terminal_output_and_byte_file_checks=True,bindings={p:io.sha(p)for p in paths}));print('E1010 full source/byte/manifest/document/process controls PASS',len(cases))
