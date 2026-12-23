from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1017_io as io
from tools.E1017_owned_inputs import bind
from tools.E1017_driver import run
Q=io.BASE+'/qualification/process_v1'
def main():
 io.local(Q).mkdir(parents=True,exist_ok=False);faults=['failure','missing','deadline','disagreement','documents_ledger_missing','documents_ledger_mutation','documents_receipt_missing','documents_receipt_mutation','pixels_ledger_missing','pixels_ledger_mutation','scores_ledger_missing','scores_ledger_mutation','groups_ledger_missing','groups_ledger_mutation','scores_receipt_missing','groups_receipt_mutation','plane_missing','plane_mutation','input_mutation'];cases=[]
 for n,(role,fault) in enumerate([(None,None)]+[(r,f) for r in ['A','B'] for f in faults]):
  root=Q+'/'+str(n);c=bind(root);c['faults']={} if role is None else {role:fault};config=root+'/config.json';io.write(config,c);a=run(config,root+'/run',True);io.write(root+'/audit.json',a)
  if role is None:assert a['prediction_pass'] is True and a['secondary_prediction_pass'] is True
  else:assert a['prediction_pass'] is None and a['projection'] is None,(role,fault,a['P0'])
  assert a['all_owned_children_ended'];cases.append(dict(role=role,fault=fault,pass_check=True))
 paths=['tools/E1017_driver.py','tools/E1017_worker.py','tools/E1017_audit.py','tools/E1017_owned_inputs.py','tools/qualify_E1017_process.py','tools/E1010_process_tree_v2.py'];io.write('data/metadata/E1017_process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,actual_new52_interpretations=0,bindings={p:io.sha(p) for p in paths}));print('E1017 both-position artifact/source/process controls PASS; real52uninterpreted.')
if __name__=='__main__':main()
