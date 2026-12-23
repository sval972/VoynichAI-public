from pathlib import Path
import sys,ast,hashlib,subprocess,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools import E834_io as io,E834_preflight as gate
reg=io.read('data/metadata/E834_preregistration.json');q=io.read(io.BASE+'/qualification.json')
assert q['status']=='PASS' and len(q['real_process_cases'])==3 and len(q['actual_subprocess_stages'])==3
tags=['E834_registration_v2','E834_qualification_v1'];guards=[];paths=[]
for tag in tags:
 for suffix in ['.log','_guard.json']:
  p='logs/storage_resume_2026_10_03/'+tag+suffix;assert io.local(p).is_file() and io.local(p).stat().st_size>0;paths.append(p)
 guards.append(io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json'))
assert gate.validate(reg,*guards)
assert not io.local(io.BASE+'/production').exists() and not io.local(io.BASE+'/reference').exists()
paths += [p.relative_to(io.R).as_posix() for p in io.R.glob('tools/*E834*.py')]+['experiments/E834_WILLIS_READINESS_AUDIT_PROTOCOL.md','experiments/E834_REGISTRATION_PATH_ADDENDUM_v2.md','data/metadata/E834_preregistration.json']
paths += [p.relative_to(io.R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
assert subprocess.check_output(['git','rev-parse','--verify','dd8b1851b^{commit}'],cwd=io.R,text=True).strip().startswith('dd8b1851b')
runtime=io.read('data/metadata/E833_code_freeze.json')['runtime_files'];assert len(runtime)==284
for r in runtime:assert hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()==r['sha256']
io.write('data/metadata/E834_code_freeze.json',dict(utc=io.now(),registration_commit='dd8b1851b',bindings={p:io.sha(p) for p in sorted(set(paths))},runtime_files=runtime,selected_runtime_not_full_machine=True,actual_guarded_registration_qualification_preflight=True,before_actual_source_record_comparison=True))
print(json.dumps(dict(frozen_files=len(set(paths)),selected_runtime=len(runtime))))
