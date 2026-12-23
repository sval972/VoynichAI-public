from pathlib import Path
import sys,json,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E817_io as io
q=io.read(io.BASE+'/qualification_v4.json');assert q['status']=='PASS' and q['no_network'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==8 and len(q['actual_owned_render_process_cases'])==4
g=io.read('logs/storage_resume_2026_10_03/E817_qualification_v4_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for name in ['geometry','render','geometry_audit.json','pre_view_audit.json','observations']:assert not io.local(io.BASE+'/'+name).exists()
paths=[p.relative_to(R).as_posix() for p in R.glob('tools/*E817*.py')]+['experiments/E817_WILLIS_FIVE_SECRET_RULES_PROTOCOL.md','data/metadata/E817_preregistration.json','logs/storage_resume_2026_10_03/E817_qualification_v4.log','logs/storage_resume_2026_10_03/E817_qualification_v4_guard.json']
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
paths += [p.relative_to(R).as_posix() for p in (R/'results/E817/source_free_corrections_v1').rglob('*') if p.is_file()]
paths += [p.relative_to(R).as_posix() for p in (R/'results/E817/source_free_corrections_v2').rglob('*') if p.is_file()]
paths += ['logs/storage_resume_2026_10_03/E817_qualification_v2.log','logs/storage_resume_2026_10_03/E817_qualification_v2_guard.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/E817/source_free_corrections_v3').rglob('*') if p.is_file()]
paths += ['logs/storage_resume_2026_10_03/E817_qualification_v3.log','logs/storage_resume_2026_10_03/E817_qualification_v3_guard.json']
paths += ['logs/storage_resume_2026_10_03/E817_qualification_v1.log','logs/storage_resume_2026_10_03/E817_qualification_v1_guard.json']
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED),Path(io.RENDERER)]+list(Path(io.RENDERER).parent.glob('*.dll'))
for package in ['pypdf','PIL']:files += [p for p in (Path(io.BUNDLED).parent/'Lib/site-packages'/package).rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E817_code_freeze.json',dict(utc=io.now(),before_source_geometry_render_views=True,qualification_guard_tag='E817_qualification_v4',registration_commit='2008d28fd',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_machine_inventory=True,no_network_or_text_extraction=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime))))
