from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1016_io as io
from tools.E1016_owned_inputs import bind,clone
from tools.E1016_driver import run
from tools.E1016_problem import after
Q=io.BASE+'/qualification/process_v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);scenarios=[(None,None)]+[(r,f) for r in ['A','B'] for f in ['failure','missing','deadline','disagreement','manifest_missing','manifest_mutation','receipt_missing','receipt_mutation','body_missing','body_mutation','input_mutation']]+[('B',f) for f in ['native_capture_missing','native_capture_mutation','native_terminal_missing','native_terminal_mutation']];checks=[]
 for n,(role,fault) in enumerate(scenarios):
  root=Q+'/'+str(n);problem,_=bind(root);config=root+'/config.json';io.write(config,dict(problem=problem,faults={} if role is None else {role:fault}));audit=run(config,root+'/run',True);io.write(root+'/audit.json',audit)
  if role is None:assert audit['prediction_pass'] is True and audit['complete_member_manifests_identical'] is True and audit['all_full_member_files_identical'] is True and audit['native_terminal_output_files_intact'] is True and audit['projection']['complete_members']==8
  else:assert audit['prediction_pass'] is None and audit['projection'] is None,(role,fault,audit['P0'])
  assert audit['all_owned_children_ended'];checks.append(dict(role=role,fault=fault,pass_check=True))
 root=Q+'/archive_identity';p,_=bind(root)
 with io.local(p['archives'][0]['path']).open('ab') as f:f.write(b'owned')
 try:after(p);raise RuntimeError('changed source archive accepted')
 except ValueError:pass
 paths=['tools/E1016_driver.py','tools/E1016_worker.py','tools/qualify_E1016_process.py','tools/E1016_owned_inputs.py','tools/E1016_native.py','tools/E1010_process_tree_v2.py'];io.write('data/metadata/E1016_process_qualification.json',dict(utc=io.now(),status='PASS',cases=checks,archive_identity_after_control=True,actual_new_payload_opens=0,later_model_predictions_not_executed=True,bindings={p:io.sha(p) for p in paths}));print('E1016 both-position process/full-manifest/body/native/source controls PASS; real members unopened.')
if __name__=='__main__':main()
