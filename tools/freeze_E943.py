from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E943_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
assert io.local(r['source_path']).stat().st_size==r['source_bytes']and io.sha(r['source_path'])==r['source_SHA256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['no_network_or_actual_PDF_processing']and q['all_owned_children_ended']and len(q['real_actor_partial_controls_BOTH_positions'])==6
tags=['OP_E943_outline_history_v1','OP_E943_registration_v1','OP_E943_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local('results/E942/v1/qualification/v3/run_positive_final.json').exists()
for scope in ['E937','E939','E940']:assert all(not io.local(p).exists()for p in io.read('data/metadata/'+scope+'_exposure_log.json')['conditional_original_missing_paths'])
for scope in ['E939','E940']:assert list(io.local('results/'+scope+'/v1/run/metadata').iterdir())==[]
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E943.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes(),p
paths=set(r['bindings'])|{io.REG,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E943*'),('data/metadata','E943*'),('results/E943','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+suffix for suffix in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
files={v['path']:v['sha256']for v in io.read('data/metadata/E942_selected_bundle_runtime.json')['runtime_files']}
for p in {sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re]}:files[p]=hashlib.sha256(Path(p).read_bytes()).hexdigest()
for p,h in files.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E943_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=h)for p,h in sorted(files.items())],before_new_source_PDF_processing=True,no_network_or_render_authorized=True,fullfresh_actual_final_path_qualified=True,prior_E942_lint_exposure_addendum_authoritative=True,selected_runtime_fingerprints_not_full_environment=True));print('E943 qualified local heading metadata scope frozen before actual PDF textprocessing.')
