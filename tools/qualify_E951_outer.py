from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
from tools.E951_outer import drive
from tools.E844_io import decode
from tools.E918_controller import pack
root=io.BASE+'/qualification/outer_v1';io.local(root).mkdir(exist_ok=False);q=io.read(io.BASE+'/qualification.json')
assert q['status']=='PASS'and q['network_requests']==0
for role in ['A','B']:assert io.sha('tools/E951_text_'+role+'.py')==io.sha('tools/E942_text_'+role+'.py')
out=root+'/positive_run';dest=root+'/positive_final.json'
t=drive([io.WORKER,'-I','-S','-B','-X','utf8','tools/E951_driver.py',q['positive_input_root'],q['positive_input_raw'],out,dest],root+'/positive',90)
assert t['returncode']==0 and t['child_ended']and not t['timeout'];a=io.read(dest)
assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='SCOPED_IDENTITY_AND_OUTLINE_POINTER_ONLY'and a['prediction_pass']is True and a['all_owned_children_ended']and a['metadata']['page_count']==6
cases=['positive_whole_composite_final']
for name,code,limit in [('failure','raise SystemExit(7)',5),('standalone_success_without_final','print(1)',5),('deadline','import time;time.sleep(5)',.1)]:
 t=drive([io.WORKER,'-I','-S','-B','-c',code],root+'/'+name,limit)
 assert t['child_ended']and(t['timeout']if name=='deadline'else t['returncode']==7 if name=='failure'else t['returncode']==0)
 assert not io.local(root+'/'+name+'_final.json').exists();cases.append(name)
strict=[]
for name,b in [('duplicate',b'{"x":1,"x":2}'),('nonfinite',b'{"x":NaN}'),('surrogate',b'{"x":"\\ud800"}'),('badUTF8',bytes([255]))]:
 try:decode(b)
 except(ValueError,UnicodeError):strict.append(name)
 else:raise AssertionError(name)
try:pack([('metadata',{}),('metadata',{})])
except ValueError:strict.append('duplicate_final_key')
else:raise AssertionError('pack')
io.write(io.BASE+'/outer_qualification.json',dict(utc=io.now(),status='PASS',cases=cases,strict_refusals=strict,identity_kernels_byte_identical_to_E942=True,all_owned_children_ended=True,network_requests=0,no_actual_source_processing=True,positive_whole_final=dest))
print('E951 outer positive whole-composite final, failure/deadline/success and strictJSON controls PASS; no source.')
