from pathlib import Path
import sys,ast,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E811_io as io
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and len(q['real_owned_process_cases'])==3
g=io.read('logs/storage_resume_2026_10_03/E811_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events'];assert not io.local(io.BASE+'/derivations.json').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E811*.py')]+['experiments/E811_WILLIS_TWO_CVC_DERIVATIONS_PROTOCOL.md','data/metadata/E811_preregistration.json','logs/storage_resume_2026_10_03/E811_qualification_v1.log','logs/storage_resume_2026_10_03/E811_qualification_v1_guard.json']+[p.relative_to(R).as_posix() for p in (R/io.BASE).rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
files=sorted(set([Path(sys.executable),Path(io.BUNDLED)]));runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
io.write('data/metadata/E811_code_freeze.json',dict(utc=io.now(),registration_commit='f56b15056',before_actual_fixed_target_comparison=True,qualification_same_symbols_synthetic_targets_only=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,finite_checks=q['check_count']))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),checks=q['check_count'])))
