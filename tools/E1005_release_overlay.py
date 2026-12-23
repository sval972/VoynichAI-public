from pathlib import Path
import subprocess
from tools import E1005_io as io
from tools.E999_release_batch import verify_commit
SUPPLEMENT='data/metadata/E1005_operational_release_v2.json'
def verify_overlay(committed=True):
 io.verify();s=io.read(SUPPLEMENT);assert s['original_freeze_SHA256']==io.sha(io.FREEZE)
 for path,h in s['bindings'].items():assert io.sha(path)==h,path
 g=io.guard('OP_E1005_operational_supplement_v2');assert s['creator_pid']==g['worker_pid'];io.guard('OP_E1005_release_lint_v2');old=io.read('logs/storage_resume_2026_10_03/OP_E1005_release_lint_v1_guard.json');assert old['worker_returncode']==1 and not old['stop_reason']and not old['storage_events']
 if committed:
  commit=subprocess.run(['git','log','-1','--format=%H','--',SUPPLEMENT],cwd=io.R,capture_output=True,text=True,check=True).stdout.strip();verify_commit(io.R,commit,[SUPPLEMENT,*s['bindings']],256*2**20)
 return s
