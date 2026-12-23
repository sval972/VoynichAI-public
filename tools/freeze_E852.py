from pathlib import Path
import sys,hashlib,ast,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E852_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_stage_cases'])==6 and len(q['actual_strictbyte_recorder_cases'])==8 and len(q['real_owned_renderer_controls'])==4 and q['actual_original_book_render_or_views']==0
b=io.read(io.BASE+'/qualification/bounds/qualification.json');assert b['status']=='PASS' and len(b['cases'])==12
tags=['E852_registration_v1','E852_qualification_v1','E852_bounds_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for p in [io.BASE+'/work',io.BASE+'/observations',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E852_BOTANICAL_FRONTMATTER_PHYSICAL_REVIEW_PROTOCOL.md','tools/register_E852.py','logs/storage_resume_2026_10_03/E852_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E852*'),('experiments','E852*'),('data/metadata','E852*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in (R/'results/E852').rglob('*') if p.is_file()]
paths += ['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/E841_render_process.py','tools/E851_contract.py','tools/E851_reference.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/run_with_storage_base_guard_v4.py']
paths += ['logs/storage_resume_2026_10_03/'+t+s for t in tags for s in ['.log','_guard.json']]+list(reg['bindings']);paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for scope in ['E847','E851']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
renderer=Path(io.RENDERER);runtime[renderer.as_posix()]=dict(path=renderer.as_posix(),bytes=renderer.stat().st_size,sha256=hashlib.sha256(renderer.read_bytes()).hexdigest())
io.write('data/metadata/E852_code_freeze.json',dict(utc=io.now(),before_actual_source_render_or_views=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),selected_runtime_fingerprints_not_complete_OS_or_native_dependency_inventory=True,qualification_cases=q['case_count']+len(b['cases']),no_original_source_pixels_yet=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count']+len(b['cases']),registration_commit=commit)))
