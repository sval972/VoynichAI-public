from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E871_io as io
from tools.E871_verify import check
io.verify();io.assert_permit();a=check(io.BASE+'/run',io.REG);start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E871_pipeline_v1_guard.json');freeze=io.read('data/metadata/E871_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
for path in io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']:assert not io.local(path).exists(),path
assert list(io.local('results/E867/v1/reading').iterdir())==[]
paths=list(io.read(io.REG)['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E871_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for tag in ['OP_E871_freeze_v1','OP_E871_launch_gate_v1','E871_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,referenced_payload_reads_stat_resolve_readlink=0,E870_original_partial_absences_unchanged=True,total_original_P0_partial_scopes=13);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
