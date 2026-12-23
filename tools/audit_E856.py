from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E856_io as io
from tools.E856_verify import check
io.verify();a=check(io.BASE+'/run','ACTUAL_REGISTERED_INPUTS');g=io.read('logs/storage_resume_2026_10_03/E856_pipeline_v1_guard.json');start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');assert g['worker_pid']==start['parent_pid'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
paths=list(io.read('data/metadata/E856_code_freeze.json')['bindings'])+list(io.read(io.REG)['bindings'])+['data/metadata/E856_code_freeze.json',io.REG]+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
paths += [io.BASE+'/launch_permit.json']+['logs/storage_resume_2026_10_03/'+t+s for t in ['OP_E856_freeze_v1','OP_E856_launch_gate_v1','E856_pipeline_v1'] for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_final_once=True,metadata_only_no_new_source_pixel_exposure=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
