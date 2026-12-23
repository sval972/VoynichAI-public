from pathlib import Path
import sys,re,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,local
from tools.project_stream_hash_OP import sha
scope=sys.argv[1];assert re.fullmatch('E[0-9]+',scope);freeze='data/metadata/'+scope+'_code_freeze.json';v=read(freeze);tag=v.get('completed_freeze_guard_tag','OP_'+scope+'_freeze_v1');assert re.fullmatch('OP_'+re.escape(scope)+'_freeze_v[0-9]+',tag);guard='logs/storage_resume_2026_10_03/'+tag+'_guard.json';g=read(guard);assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and g['started_utc']<=v['utc']<=g['finished_utc']
for p,h in v['bindings'].items():assert sha(p)==h,p
paths=set(v['bindings'])|{freeze,guard,guard.replace('_guard.json','.log'),'tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py'};payload=b''.join(p.encode('utf8')+b'\0' for p in sorted(paths));check=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert check.returncode in [0,1] and not check.stdout;out='tmp/'+scope+'_release_pathspec.bin';local(out).open('xb').write(payload);print(json.dumps(dict(status='EXACT_STAGE_PLAN_READY',paths=len(paths),output=out,guard_tag=tag,ignored_paths=0)))
