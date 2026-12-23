from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E1005_tree_driver import run
from tools.E1005_owned_packets import defaults,pair
root=io.BASE+'/qualification/process';io.local(root).mkdir(parents=True,exist_ok=False);cases=[]
def one(name,faults=None,values=None,error_slot=None):
 values=defaults()if values is None else values;paths=pair(root+'/'+name+'_input',values=values,error_slot=error_slot);config=root+'/'+name+'.json';io.write(config,dict(packets=paths,owned_expected_tree=values[0]['sha'],faults={}if faults is None else faults));a=run(config,root+'/'+name,True);assert a['all_owned_children_ended'];io.write(root+'/'+name+'_audit.json',a);cases.append(name);return a
a=one('positive');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is True and a['background_candidate_condition']is True and a['complete_node_certificate_ledgers_identical']is True and a['root_payload_bytes_identical']is True
v=defaults();v[0]['sha']='1'*40;v[0]['url']=io.read(io.SOURCE)['git_prefix']+'trees/'+v[0]['sha'];a=one('negative',values=v);assert a['prediction_pass']is False
a=one('unavailable',error_slot=0);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['projection']['inventory']is None and a['complete_node_certificate_ledgers_identical']is None
v=defaults();v[0]['truncated']=True;a=one('contract',values=v);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['projection']is None
q=io.read(io.BASE+'/git_object_qualification.json');empty=q['Git_oracle_calls'][0]['stdout'].strip();v=[dict(sha=empty,url=io.read(io.SOURCE)['git_prefix']+'trees/'+empty,tree=[],truncated=False)];a=one('complete empty source',values=v);assert a['prediction_pass']is True and a['background_candidate_condition']is False and a['root_payload_bytes_identical']is True and a['projection']['inventory']['returned_nodes']==0
for role in ['A','B']:
 for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation','ledger_missing','ledger_mutation','root_mutation','ledger_cap']:
  a=one(role+'_'+fault,{role:fault});expected='PARTIAL_REQUIRED_METADATA_ACTOR'if fault in ['failure','missing','deadline']else'NOT_READY_ACTOR_DISAGREEMENT';assert a['P0']==expected and a['prediction_pass']is None
a=one('both ledger caps',{'A':'ledger_cap','B':'ledger_cap'});assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['prediction_pass']is None and a['projection']is None
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,full_node_certificate_metadata_root_missing_mutation_cap_controls=True,no_source_request_or_provider_objects=True,bindings={p:io.sha(p)for p in ['tools/E1005_tree_worker.py','tools/E1005_tree_driver.py','tools/E1005_io.py','tools/E1005_view.py','tools/E1005_owned_packets.py','tools/qualify_E1005_process_OP.py']}));print('E1005 full ledger/certificate/root payload process qualification PASS.')
