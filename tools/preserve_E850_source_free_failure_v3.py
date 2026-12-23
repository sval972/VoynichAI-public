from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
base='results/E850/source_free_failure_v3';io.local(base+'/code').mkdir(parents=True,exist_ok=False);copied={}
for p in sorted((R/'tools').glob('*E850*')):
 if p.is_file():
  dest=base+'/code/'+p.name;io.local(dest).open('xb').write(p.read_bytes());copied[dest]=io.sha(dest)
g=io.read('logs/storage_resume_2026_10_03/E850_qualification_v3_guard.json');assert g['worker_returncode']==1 and not g['stop_reason'] and not g['storage_events'] and not io.local(io.BASE+'/run').exists() and not io.local(io.RAW).exists()
paths=['logs/storage_resume_2026_10_03/E850_qualification_v3'+s for s in ['.log','_guard.json']]+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/qualification/v3').rglob('*') if p.is_file()]
io.write('data/metadata/E850_source_free_failure_v3.json',dict(utc=io.now(),before_actual_source_requests=True,actual_GETs=0,actual_P0_partial=False,stage='reading receipt wrapper rejected nested qualification/v3 fixture directory',independent_nonempty_native_binary_hashes_and_staged_checks_completed_before_failure=True,original_code_copies=copied,original_diagnostic_bindings={p:io.sha(p) for p in paths},next_fix='Additive recorder_v4 permits canonical nested synthetic reading fixture paths only, production path remains exact',positive_source_identities_routes_hash_gates_unchanged=True));print(json.dumps(dict(preserved_code_files=len(copied),preserved_diagnostic_files=len(paths))))
