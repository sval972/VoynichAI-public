from pathlib import Path
import sys,ast,json,hashlib,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E823_io as io
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and len(q['real_process_cases'])==3 and len(q['actual_subprocess_stages'])==3
g=io.read('logs/storage_resume_2026_10_03/E823_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not io.local(io.BASE+'/production').exists() and not io.local(io.BASE+'/reference').exists()
paths=[p.relative_to(io.R).as_posix() for p in io.R.glob('tools/*E823*.py')]+['experiments/E823_WILLIS_UI_CONTEXT_CERTIFICATE_PROTOCOL.md','data/metadata/E823_preregistration.json','logs/storage_resume_2026_10_03/E823_qualification_v1.log','logs/storage_resume_2026_10_03/E823_qualification_v1_guard.json']
paths += [p.relative_to(io.R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
assert subprocess.check_output(['git','rev-parse','--verify','39742475a^{commit}'],cwd=io.R,text=True).strip().startswith('39742475a')
runtime=[dict(path=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set([Path(sys.executable),Path(io.BUNDLED)]))]
io.write('data/metadata/E823_code_freeze.json',dict(utc=io.now(),registration_commit='39742475a',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_executables_not_full_runtime=True,before_actual_source_record_comparison=True))
print(json.dumps(dict(frozen_files=len(paths),executable_files=len(runtime))))
