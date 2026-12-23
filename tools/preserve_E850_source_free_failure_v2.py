from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E850_io as io
base='results/E850/source_free_failure_v2';io.local(base+'/code').mkdir(parents=True,exist_ok=False);copied={}
for p in sorted((R/'tools').glob('*E850*')):
 if p.is_file():
  dest=base+'/code/'+p.name;io.local(dest).open('xb').write(p.read_bytes());copied[dest]=io.sha(dest)
g=io.read('logs/storage_resume_2026_10_03/E850_qualification_v2_guard.json');assert g['worker_returncode']==1 and not g['stop_reason'] and not g['storage_events'] and not io.local(io.BASE+'/run').exists() and not io.local(io.RAW).exists()
t=io.read(io.BASE+'/qualification/v2/Certutil_digest_0_md5_terminal.json');assert t['child_ended'] and t['returncode']==2147943406 and not t['timeout'] and io.local(io.BASE+'/qualification/v2/binary_fixture_0.bin').stat().st_size==0
paths=['logs/storage_resume_2026_10_03/E850_qualification_v2'+s for s in ['.log','_guard.json']]+[p.relative_to(R).as_posix() for p in io.local(io.BASE+'/qualification/v2').rglob('*') if p.is_file()]
io.write('data/metadata/E850_source_free_failure_v2.json',dict(utc=io.now(),before_actual_source_requests=True,actual_GETs=0,actual_P0_partial=False,stage='Native certutil MD5 returned ERROR_FILE_INVALID on zero-byte fixture',error_code=t['returncode'],storage_guard_clean_not_global_disk_health_proof=True,original_code_copies=copied,original_diagnostic_bindings={p:io.sha(p) for p in paths},expected_registered_source_sizes_positive=True,no_expected_source_checksum_or_positive_admission_gate_change=True));print(json.dumps(dict(preserved_code_files=len(copied),preserved_diagnostic_files=len(paths))))
