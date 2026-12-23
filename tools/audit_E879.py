from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];prefix=R/'cache/E879/final_child_source_cache';assert not prefix.exists();prefix.mkdir(parents=True);sys.pycache_prefix=str(prefix);assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode;sys.path.insert(0,str(R))
from tools import E879_io as io
from tools.E879_verify import check
io.verify();io.assert_permit();a=check(io.BASE+'/run',io.REG);start=io.read(io.BASE+'/run/start.json');end=io.read(io.BASE+'/run/summary.json');g=io.read('logs/storage_resume_2026_10_03/E879_pipeline_v1_guard.json');freeze=io.read('data/metadata/E879_code_freeze.json');permit=io.read(io.BASE+'/launch_permit.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason'] and g['worker_pid']==start['parent_pid'] and freeze['utc']<permit['utc']<start['utc'] and g['started_utc']<=start['utc']<=end['utc']<=g['finished_utc']
reg=io.read(io.REG);paths=list(reg['bindings'])+list(freeze['bindings'])+[io.REG,'data/metadata/E879_code_freeze.json',io.BASE+'/launch_permit.json']+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/run').rglob('*') if p.is_file()]
raw=io.local(reg['raw_snapshot_root']);rawfiles=[]
if raw.exists():
 for name in reg['exact_relative_paths']:
  p=raw/name
  if p.exists():assert p.is_file();rawfiles.append(p.relative_to(R).as_posix())
 assert sorted(p.relative_to(R).as_posix() for p in raw.rglob('*') if p.is_file())==sorted(rawfiles)
paths+=rawfiles
if a['projection']is not None:
 assert len(rawfiles)==reg['exact_file_count']
 for row in a['projection']['files']:assert io.sha(row['raw_copy_path'])==row['SHA256']==row['raw_copy_SHA256'] and io.local(row['raw_copy_path']).stat().st_size==row['bytes']==row['raw_copy_bytes']
for tag in ['OP_E879_freeze_v1','OP_E879_launch_gate_v1','E879_pipeline_v1']:
 gg=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert gg['worker_returncode']==0 and not gg['storage_events'] and not gg['stop_reason'];paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
assert sum(p.stat().st_size for base in [io.local(io.BASE),R/'cache/E879',raw] if base.exists() for p in base.rglob('*') if p.is_file())<reg['new_output_cap']
a.update(utc=io.now(),bindings={p:io.sha(p) for p in sorted(set(paths))},original_independent_final_once=True,raw_copy_paths=rawfiles,local_ignored_raw_not_clone_availability=True,no_target_imports_or_historical_E877_byte_backfill=True,total_original_P0_partial_scopes=14,final_source_cache_prefix=str(prefix));a['checked_bindings']=len(a['bindings']);io.write(io.BASE+'/independent_audit.json',a);print(json.dumps({k:a[k] for k in ['P0','P1','checked_bindings']}))
