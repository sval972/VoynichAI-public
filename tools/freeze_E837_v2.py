from pathlib import Path
import sys,ast,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E837_io as io,E837_contract as p
from tools.E837_preflight_v2 import preflight
reg=io.read('data/metadata/E837_preregistration.json');assert preflight(R,reg) and reg['url']==p.URL and reg['expected_size']==p.SIZE and reg['expected_md5']==p.MD5
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==14 and len(q['actual_owned_process_controls'])==3
assert not io.local(io.BASE+'/run').exists() and not io.local('data/raw/external_methods/E837').exists() and not io.local('data/metadata/E837_network_permission.json').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E837*.py')]+['experiments/E837_EXACT_MORPHOLOGY_PDF_ACQUISITION_PROTOCOL.md','data/metadata/E837_preregistration.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['E837_registration_v1','E837_qualification_v2'] for suffix in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set([Path(sys.executable),Path(io.BUNDLED)]))]
io.write('data/metadata/E837_code_freeze.json',dict(utc=io.now(),before_source_request=True,registration_commit='0d190c97a',qualification_guard_tag='E837_qualification_v2',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_full_runtime_inventory=True,shared_stdlib_SSL_OS_trust_dependence=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime))))
