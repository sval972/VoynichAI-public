from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
from tools.E948_outer import drive
root=io.BASE+'/qualification/outer_v1';io.local(root).mkdir(exist_ok=False)
base=dict(width=2,height=2,connectivity=4,scope='ALL_INTERVALS',expected_intervals=81,expected_completion_visits=256)
source=root+'/spec.json';io.write(source,base);out=root+'/positive_run';dest=root+'/positive_final.json'
t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E948_final_driver.py',source,out,dest,'qualification'],root+'/positive',30)
assert t['returncode']==0 and t['child_ended']and not t['timeout']and io.read(dest)['prediction_pass']is True
cases=['positive_full_final']
for name,code,limit in [('failure','raise SystemExit(7)',5),('success_without_final','print(1)',5),('deadline','import time;time.sleep(5)',.1)]:
 t=drive([io.WORKER,'-I','-S','-B','-c',code],root+'/'+name,limit)
 assert t['child_ended']and(t['timeout']if name=='deadline'else t['returncode']==7 if name=='failure'else t['returncode']==0)
 assert not io.local(root+'/'+name+'_final.json').exists();cases.append(name)
io.write(io.BASE+'/outer_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,all_owned_children_ended=True,no_actual_3x3_exhaustive_run=True,source_free=True))
print('E948 outer receipt/deadline/positive whole-final controls PASS; no main3x3 run.')
