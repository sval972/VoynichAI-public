from pathlib import Path
import sys,ast,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E836_io as io
from tools.E836_preflight import preflight
assert preflight(R,io.read('data/metadata/E836_preregistration.json'))
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==14 and len(q['actual_owned_process_controls'])==3 and len(q['actual_reader_cases'])==3
assert not io.local(io.BASE+'/run').exists() and not io.local('data/raw/external_methods/E836').exists() and not io.local('data/metadata/E836_network_permission.json').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E836*.py')]+['experiments/E836_ZENODO_RECORD_IDENTITY_PROTOCOL.md','data/metadata/E836_preregistration.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['E836_registration_v1','E836_qualification_v1'] for suffix in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED)]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E836_code_freeze.json',dict(utc=io.now(),before_source_request=True,registration_commit='3b1ec5460',qualification_guard_tag='E836_qualification_v1',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_full_runtime_inventory=True,shared_stdlib_SSL_OS_trust_dependence=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime))))
