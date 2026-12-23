from pathlib import Path
import sys,ast,json,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E841_io as io
from tools.E841_preflight import preflight
from tools.E841_source_identity import verify_prior
reg=io.read('data/metadata/E841_preregistration.json');assert preflight(R,reg);verify_prior(R,reg)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['no_network'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==8 and len(q['actual_owned_render_process_cases'])==4
for name in ['geometry','render','geometry_audit.json','pre_view_audit.json','observations']:assert not io.local(io.BASE+'/'+name).exists()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E841*.py')]+['experiments/E841_PASTICHE_RARE_EVENT_REVIEW_PROTOCOL.md','data/metadata/E841_preregistration.json','tools/E839_contract_v3.py','tools/E839_identity_v3.py','tools/E839_reference_v3.py','tools/E839_identity_reference_v3.py']
paths += ['logs/storage_resume_2026_10_03/'+tag+suffix for tag in ['E841_registration_v1','E841_qualification_v1'] for suffix in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(io.BUNDLED),Path(io.RENDERER)]+list(Path(io.RENDERER).parent.glob('*.dll'))
for package in ['pypdf','PIL']:files += [p for p in (Path(io.BUNDLED).parent/'Lib/site-packages'/package).rglob('*') if p.is_file() and p.suffix in ['.py','.pyd','.dll']]
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/E841_code_freeze.json',dict(utc=io.now(),before_actual_source_geometry_render_or_views=True,registration_commit='f6acc6eac',qualification_guard_tag='E841_qualification_v1',bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_full_machine_inventory=True,reused_prior_title_author_identity_same_SHA_not_independent=True))
print(json.dumps(dict(frozen_files=len(paths),runtime_files=len(runtime),finite_checks=q['case_count'])))
