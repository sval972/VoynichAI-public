from pathlib import Path
import sys,json,hashlib,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E813_io as io
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/integration.json');assert q['status']=='PASS' and q['primitive_comparisons']==28672 and len(q['owned_process_cases'])==3 and z['status']=='PASS' and len(z['cases'])==2
for tag in ['E813_qualification_v1','OP_E813_integration_v1']:
    g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not io.local(io.BASE+'/source').exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E813*.py')]+[p.relative_to(R).as_posix() for p in R.glob('experiments/E813*') if p.is_file()]+['data/metadata/E813_preregistration.json','data/metadata/E813_protocol_amendment_v2.json']
paths += ['logs/storage_resume_2026_10_03/'+tag+s for tag in ['E813_qualification_v1','OP_E813_integration_v1'] for s in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in (R/io.BASE).rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
files=[Path(sys.executable),Path(io.BUNDLED)]+[p for p in (Path(io.BUNDLED).parent/'Lib/site-packages/PIL').rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E813_code_freeze.json',dict(utc=io.now(),registration_commit='9ea5d5045',prospective_amendment_commit='f9384a99e',before_source_pixel_analysis=True,two_source_decodes_per_v2=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),before_source_pixels=True)))
