from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E908_io as io
from tools.run_E908 import pipeline
from tools.E908_verify import check
base=io.BASE+'/qualification/final_branches';io.local(base).mkdir();src=io.BASE+'/qualification/v2/synthetic.xml';cases=[]
for label in ['worker_failed_same_command','worker_missing_result_same_command','timeout_same_command']:
 def owner(cmd,stem,timeout):
  worker='tools/E908_metadata_worker.py'in cmd
  if worker and label=='worker_failed_same_command':io.write(cmd[-1],dict(SYNTHETIC_exclusive_output_collision=True))
  s=io.owned(cmd,stem,0.000001 if label=='timeout_same_command' else timeout)
  if worker and label=='worker_missing_result_same_command' and s['returncode']==0:io.local(cmd[-1]).rename(io.local(cmd[-1]+'.preserved'))
  return s
 out=base+'/'+label;assert not pipeline(out,io.FIXTURES[0],src,owner=owner);a=check(out,io.FIXTURES[0],src);assert a['P0']=='PARTIAL_REQUIRED_STAGE_OR_DEADLINE';cases.append(label)
io.write(base+'/qualification.json',dict(utc=io.now(),status='PASS',source_free=True,actual_same_command_required_failure_cases=cases,no_actual_book_source_or_network=True));print(json.dumps(dict(status='PASS',cases=cases)))
