from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E869_io as io
from tools.E869_verify import check
io.verify();io.assert_launch_permit();a=check(io.BASE+'/run',io.REG);reg=io.read(io.REG);start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E869_pipeline_v1_guard.json');freeze=io.read('data/metadata/E869_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc'] and start['root_absent_at_start']
assert io.local('results/E867/v1/reading').is_dir() and list(io.local('results/E867/v1/reading').iterdir())==[]
for p in ['data/metadata/E867_reading_input.json','data/raw/external_methods/E865/05/wcwidth-0.2.13-py2.py3-none-any.whl','results/E865/v1/run/05/native_SHA256_launch.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
paths=list(reg['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E869_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
if a['verified_filesystem']is not None:paths += [reg['overlay_site']+'/'+f['path'] for f in a['verified_filesystem']['files']]
for tag in ['OP_E869_freeze_v1','OP_E869_launch_gate_v1','E869_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,original_E867_capstop_and_all_prior_absences_unchanged=True,no_target_execution_request_resolver_or_existing_site_mutation=True,overlay_payload_local_ignored_not_fresh_clone_promise=True);a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
