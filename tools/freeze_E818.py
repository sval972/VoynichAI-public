from pathlib import Path
import sys,ast,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E818_io as io
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and len(q['stage_cases'])==8 and len(q['owned_process_cases'])==3
g=io.read('logs/storage_resume_2026_10_03/E818_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not io.local(io.BASE+'/pre_view_audit.json').exists() and not io.local(io.BASE+'/observations').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E818*.py')]+['experiments/E818_WILLIS_PLANET_TABLE_TRANSCRIPTION_PROTOCOL.md','data/metadata/E818_preregistration.json','logs/storage_resume_2026_10_03/E818_qualification_v1.log','logs/storage_resume_2026_10_03/E818_qualification_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
files=[Path(sys.executable),Path(io.BUNDLED)]+[p for p in (Path(io.BUNDLED).parent/'Lib/site-packages/PIL').rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime=[dict(path=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in sorted(set(files))]
assert subprocess.check_output(['git','rev-parse','--verify','497300031^{commit}'],cwd=R,text=True).strip().startswith('497300031')
io.write('data/metadata/E818_code_freeze.json',dict(utc=io.now(),registration_commit='497300031',before_new_source_PNG_decode_or_repeat=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_count=q['case_count']))
print(json.dumps(dict(frozen_files=len(paths),selected_runtime_files=len(runtime))))
