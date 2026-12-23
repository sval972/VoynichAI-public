from pathlib import Path
import sys,hashlib,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E826_io as io
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and len(q['stage_cases'])==4 and len(q['owned_process_cases'])==3 and q['corrupt_PNG_pre_view_refused_no_final_claimed']
g=io.read('logs/storage_resume_2026_10_03/E826_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not io.local(io.BASE+'/pre_view_audit.json').exists() and not io.local(io.BASE+'/observations').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E826*.py')]+['experiments/E826_WILLIS_PRINTED_FORM_IDENTIFICATION_PROTOCOL.md','data/metadata/E826_preregistration.json','logs/storage_resume_2026_10_03/E826_qualification_v1.log','logs/storage_resume_2026_10_03/E826_qualification_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in (R/io.BASE).rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
files=[Path(sys.executable),Path(io.BUNDLED)]+[p for p in (Path(io.BUNDLED).parent/'Lib/site-packages/PIL').rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime=[dict(path=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in sorted(set(files))]
io.write('data/metadata/E826_code_freeze.json',dict(utc=io.now(),registration_commit='7f644ff8e',before_repeated_source_views=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_count=q['case_count']))
print(json.dumps(dict(frozen_files=len(paths),selected_runtime_files=len(runtime))))
