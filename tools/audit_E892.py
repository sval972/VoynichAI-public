from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];prefix=R/'cache/E892/final_child_source_cache';assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;sys.path.insert(0,str(R))
from tools import E892_io as io
from tools.E892_verify import check
io.verify();io.assert_permit();a=check(io.BASE+'/run',io.REG);start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E892_pipeline_v1_guard.json');freeze=io.read('data/metadata/E892_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
reg=io.read(io.REG);paths=list(reg['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E892_code_freeze.json',io.BASE+'/launch_permit.json',reg['font_source']['path']]+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
for tag in ['OP_E892_freeze_v1','OP_E892_launch_gate_v1','E892_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
assert sum(p.stat().st_size for base in [io.local(io.BASE),R/'cache/E892'] for p in base.rglob('*') if p.is_file())<reg['new_output_cache_cap']
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,total_original_P0_partial_scopes=15,actual_control_rasters_realprompt_encoding_weightreads_model_forwards=0,final_source_cache_prefix=str(prefix));a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
