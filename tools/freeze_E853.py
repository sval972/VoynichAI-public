from pathlib import Path
import sys,hashlib,ast,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E853_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
build=io.read('data/metadata/E853_adapter_build_manifest.json')
for x in build['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_stage_cases'])==6 and len(q['actual_strictbyte_recorder_cases'])==8 and q['actual_original_book_render_or_views']==0
tags=['E853_registration_v1','OP_E853_build_v1','E853_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/work',io.BASE+'/observations',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E853_BOTANICAL_PLATE_LABEL_LINK_PROTOCOL.md','tools/register_E853.py','logs/storage_resume_2026_10_03/E853_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
baseline=io.read('data/metadata/E852_code_freeze.json')
for p,h in baseline['bindings'].items():assert io.sha(p)==h,p
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E853*'),('experiments','E853*'),('data/metadata','E853*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in (R/'results/E853').rglob('*') if p.is_file()]
paths+=list(baseline['bindings'])+list(reg['bindings'])+['logs/storage_resume_2026_10_03/'+t+s for t in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
for f in baseline['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E853_code_freeze.json',dict(utc=io.now(),before_actual_source_render_or_views=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=baseline['runtime_files'],selected_runtime_fingerprints_not_complete_OS_or_native_dependency_inventory=True,qualification_cases=q['case_count'],reused_E852_bounds_PNG_renderer_controls_explicitly_not_fresh_reexecution=True));print(json.dumps(dict(files=len(paths),runtime=len(baseline['runtime_files']),checks=q['case_count'],registration_commit=commit)))
