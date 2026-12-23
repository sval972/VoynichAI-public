from pathlib import Path
import sys,ast,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E840_io as io
from tools.E840_preflight import preflight
reg=io.read('data/metadata/E840_preregistration.json');assert preflight(R,reg)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==7 and len(q['actual_reader_cases'])==3 and len(q['real_owned_process_controls'])==3
for p in [io.BASE+'/run',io.BASE+'/independent_audit.json',io.BASE+'/reading']:assert not io.local(p).exists()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E840*.py')]+['experiments/E840_PASTICHE_OUTLINE_MAP_PROTOCOL.md','data/metadata/E840_preregistration.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['E840_registration_v1','E840_qualification_v1'] for suffix in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED)]
for package in ['pypdf','pdfminer']:files += [p for p in (Path(io.BUNDLED).parent/'Lib/site-packages'/package).rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E840_code_freeze.json',dict(utc=io.now(),before_actual_source_outline_parse=True,registration_commit='aa7dcbbc4',qualification_guard_tag='E840_qualification_v1',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_complete_machine_or_dependency_inventory=True,shared_PDF_specification_and_runtime_limits=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),finite_checks=q['case_count'])))
