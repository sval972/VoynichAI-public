from pathlib import Path
import sys,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E912_io as io
from tools.E912_process import drive,verify_drive
Q=io.BASE+'/qualification/driver';cases=[]
for label in ['good','A_failed','B_failed','missing_result','deadline']:
 out=Q+'/'+label
 def owner(cmd,stem,timeout):
  role=cmd[-3]
  if label==role+'_failed':io.local(out+'/'+role).mkdir()
  s=io.owned(cmd,stem,timeout)
  if label=='missing_result'and role=='A'and s['returncode']==0:io.local(out+'/A/result.json').rename(io.local(out+'/A/preserved_original_result.json'))
  return s
 ticks=iter([0,151,152])if label=='deadline'else None
 ready=drive(out,'qualification3',owner=owner,clock=(lambda:next(ticks))if ticks else time.monotonic)
 v=verify_drive(out,'qualification3');assert ready==v['ready']==(label=='good')
 cases.append(dict(name=label,ready=ready,all_owned_children_ended=v['all_owned_children_ended']))
io.write(io.BASE+'/process_qualification.json',dict(utc=io.now(),status='PASS',source_free=True,cases=cases,no_actual4x4=True))
print('E912 actual driver success/failure/missing-output/deadline entry qualified on3x3only.')
