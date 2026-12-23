from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E930_io as io
from tools.E930_outer import drive
io.guard('OP_E930_qualification_v1');q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['no_actual_3x3_energy_enumeration']
root=io.BASE+'/qualification/outer';io.local(root).mkdir(exist_ok=False)
source=io.BASE+'/qualification/positive_pair_ties_model.json';expected=io.BASE+'/qualification/positive_pair_ties_expected.json'
out=root+'/success_run';dest=root+'/success_final.json'
r=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E930_final_driver.py',source,expected,out,dest,'qualification','',''],root+'/success')
assert r['returncode']==0 and r['child_ended']and not r['timeout'];a=io.read(dest);assert a['prediction_pass']is True and a['all_owned_children_ended']
cases=['success_full_final']
for kind in ['failure','missing','deadline']:
 r=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E930_control_worker.py',kind],root+'/'+kind,0.1 if kind=='deadline'else 60)
 assert r['child_ended']and(r['returncode']==7 if kind=='failure'else r['returncode']==0 if kind=='missing'else r['timeout']);cases.append(kind)
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_controllers_and_workers_ended=True,no_actual_3x3_energy_enumeration=True,missing_final_never_backfilled=True,controller_deadline=60))
print('E930 owned outer-controller deadline/success/failure/missing controls PASS; no actual3x3.')
