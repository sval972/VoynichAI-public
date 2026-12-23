from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1057_io_v2 as io
v=io.read(io.FREEZE);g='logs/storage_resume_2026_10_03/OP_E1057_freeze_v2_guard.json';guard=io.guard('OP_E1057_freeze_v2');assert guard['started_utc']<=v['utc']<=guard['finished_utc']
for p,h in v['bindings'].items():assert io.sha(p)==h,p
paths=set(v['bindings'])|{io.FREEZE,g,g.replace('_guard.json','.log'),'tools/prepare_E1057_release_v2_OP.py','tools/project_stream_hash_OP.py'};payload=b''.join(p.encode('utf8')+b'\0'for p in sorted(paths));c=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert c.returncode in [0,1]and not c.stdout;io.local('tmp/E1057_release_pathspec.bin').open('xb').write(payload);print('E1057 exact v2 qualified release path plan ready; '+str(len(paths))+' files.')
