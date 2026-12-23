from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];prefix=R/'cache/E877/final_child_source_cache';assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;sys.path.insert(0,str(R))
import json
from tools import E877_io as io
from tools.E877_verify import check
io.verify();io.assert_permit();a=check(io.BASE+'/run',io.REG);start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E877_pipeline_v1_guard.json');freeze=io.read('data/metadata/E877_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
for p in io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']+io.read('data/metadata/E872_process_partial.json')['original_missing_paths']:assert not io.local(p).exists(),p
for p in ['data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json','data/metadata/E873_preregistration.json']:assert not io.local(p).exists(),p
assert list(io.local('results/E867/v1/reading').iterdir())==[]
paths=list(io.read(io.REG)['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E877_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for tag in ['OP_E877_freeze_v1','OP_E877_launch_gate_v1','E877_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
assert sum(p.stat().st_size for base in [io.local(io.BASE),R/'cache/E877'] for p in base.rglob('*') if p.is_file())<io.read(io.REG)['new_output_cache_cap']
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,selected_fresh_module_hash_checks_not_third_global_payload_hash_replay=True,original_E870_E872_partials_absences_preserved=True,total_original_P0_partial_scopes=14,no_real_weights_model_source_images_or_native=True,final_source_cache_prefix=str(prefix));a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
