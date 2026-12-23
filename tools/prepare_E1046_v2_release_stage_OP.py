from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,sha
freeze='data/metadata/E1046_code_freeze_v2.json';assert not(R/'data/metadata/E1046_code_freeze.json').exists();v=read(freeze);tag=v['completed_freeze_guard_tag'];assert tag=='OP_E1046_freeze_v2';guard='logs/storage_resume_2026_10_03/'+tag+'_guard.json';g=read(guard);assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']and g['started_utc']<=v['utc']<=g['finished_utc']
for p,h in v['bindings'].items():assert sha(p)==h,p
paths=set(v['bindings'])|{freeze,guard,guard.replace('_guard.json','.log'),'tools/prepare_E1046_v2_release_stage_OP.py'};payload=b''.join(p.encode()+b'\0'for p in sorted(paths));check=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert check.returncode in [0,1]and not check.stdout;out='tmp/E1046_release_v2_pathspec.bin';(R/out).open('xb').write(payload);print(json.dumps(dict(status='EXACT_STAGE_PLAN_READY',paths=len(paths),output=out,guard_tag=tag,original_freeze_still_absent=True,ignored_paths=0)))
