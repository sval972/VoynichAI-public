from pathlib import Path
import sys,ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E819_io as io
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and len(q['real_owned_process_cases'])==3 and len(q['actual_full_subprocess_stage_cases'])==4
g=io.read('logs/storage_resume_2026_10_03/E819_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
assert not io.local(io.BASE+'/production').exists() and not io.local(io.BASE+'/reference').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E819*.py')]+['tools/E818_contract.py','tools/E818_reference.py','experiments/E819_WILLIS_SYMBOLIC_CATEGORY_CONTROL_PROTOCOL.md','data/metadata/E819_preregistration.json','logs/storage_resume_2026_10_03/E819_qualification_v1.log','logs/storage_resume_2026_10_03/E819_qualification_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime=[dict(path=p.as_posix(),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in sorted(set([Path(sys.executable),Path(io.BUNDLED)]))]
assert subprocess.check_output(['git','rev-parse','--verify','d1035e7a1^{commit}'],cwd=R,text=True).strip().startswith('d1035e7a1')
io.write('data/metadata/E819_code_freeze.json',dict(utc=io.now(),registration_commit='d1035e7a1',before_actual_source_record_production_comparison=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_executables_not_full_runtime_inventory=True,qualification_count=q['check_count']))
print(json.dumps(dict(frozen_files=len(paths),selected_executable_files=len(runtime))))
