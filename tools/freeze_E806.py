from pathlib import Path
import sys,json,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E806_io as io
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['no_network'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==8 and len(q['actual_owned_render_process_cases'])==4
g=io.read('logs/storage_resume_2026_10_03/E806_qualification_v1_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for name in ['geometry','render','geometry_audit.json','pre_view_audit.json','observations']:assert not io.local(io.BASE+'/'+name).exists()
out=io.BASE+'/runtime';io.local(out).mkdir(exist_ok=False)
for label,command in [('versions',[io.BUNDLED,'-X','utf8','-c','import sys,json,pypdf,PIL;print(json.dumps(dict(python=sys.version,pypdf=pypdf.__version__,Pillow=PIL.__version__)))']),('renderer',[io.RENDERER,'-v'])]:
    x=io.owned(command,out+'/'+label,30);io.write(out+'/'+label+'_supervisor.json',x);assert x['child_ended'] and not x['timeout'] and x['returncode']==0
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E806*.py')]+[p.relative_to(R).as_posix() for p in R.glob('experiments/E806*') if p.is_file()]+['data/metadata/E806_preregistration.json','logs/storage_resume_2026_10_03/E806_qualification_v1.log','logs/storage_resume_2026_10_03/E806_qualification_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED),Path(io.RENDERER)]+list(Path(io.RENDERER).parent.glob('*.dll'))
for package in ['pypdf','PIL']:files += [p for p in (Path(io.BUNDLED).parent/'Lib/site-packages'/package).rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime_files=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E806_code_freeze.json',dict(utc=io.now(),before_source_geometry_render_views=True,registration_commit='741c216e6',bindings={p:io.sha(p) for p in paths},runtime_files=runtime_files,selected_fingerprints_not_machine_inventory=True,no_network_or_text_extraction=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime_files),before_geometry_and_pixels=True)))
