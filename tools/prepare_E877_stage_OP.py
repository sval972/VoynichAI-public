from pathlib import Path
import sys,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E877_io as io
io.verify();g=io.read('logs/storage_resume_2026_10_03/OP_E877_freeze_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=set(io.read('data/metadata/E877_code_freeze.json')['bindings'])|{'data/metadata/E877_code_freeze.json','tools/prepare_E877_stage_OP.py','logs/storage_resume_2026_10_03/OP_E877_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E877_freeze_v1_guard.json'}
data=b''.join(p.encode('utf8')+b'\0' for p in sorted(paths));v=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=data,capture_output=True);assert v.returncode in [0,1] and not v.stdout,v.stdout.decode(errors='replace');io.local('logs/E877_release_pathspec.bin').open('xb').write(data);print(json.dumps(dict(status='EXACT_STAGE_PLAN_READY',paths=len(paths),ignored_paths=0)))
