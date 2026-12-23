from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re,ssl,urllib.request,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E942_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
amend=io.read('data/metadata/E942_amendment1.json');assert io.sha(amend['protocol'])==amend['protocol_SHA256']and amend['before_actual_source_freeze_launch_or_reading']
q=io.read(io.BASE+'/qualification_v4.json');assert q['status']=='PASS'and q['network_requests']==0 and q['all_owned_children_ended']and len(q['real_PDF_partial_controls_BOTH_positions'])==6 and len(q['real_request_partial_controls'])==3 and q['headerless_completefailure_and_bodyclock_pass']
tags=['OP_E942_PDF_history_v1','OP_E942_registration_v1','OP_E942_capture_build_v1','OP_E942_amendment1_v1','OP_E942_build_qualification_v2','OP_E942_API_repair_v1','OP_E942_newline_repair_v1','OP_E942_qualification_v4']
for tag in tags:io.guard(tag)
failed=['OP_E942_qualification_v1','OP_E942_qualification_v2','OP_E942_qualification_v3']
for tag in failed:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==1 and not g['storage_events']and not g['stop_reason']
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local(io.BASE+'/qualification/v3/run_positive_final.json').exists()
for scope in ['E937','E939','E940']:assert all(not io.local(p).exists()for p in io.read('data/metadata/'+scope+'_exposure_log.json')['conditional_original_missing_paths'])
for scope in ['E939','E940']:assert list(io.local('results/'+scope+'/v1/run/metadata').iterdir())==[]
assert not io.local('results/E917/v1/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E942.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes(),p
paths=set(r['bindings'])|{io.REG,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E942*'),('data/metadata','E942*'),('experiments','E942*'),('results/E942','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+failed:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable}|{module.__file__ for module in [json,hashlib,datetime,re,ssl,urllib.request,urllib.parse]};files={x['path']:x['sha256']for x in io.read('data/metadata/E942_selected_bundle_runtime.json')['runtime_files']}
files.update({p:hashlib.sha256(Path(p).read_bytes()).hexdigest()for p in runtime})
for p,h in files.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E942_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=h)for p,h in sorted(files.items())],before_first_approved_context_source_request=True,first_actual_exec_context='require_escalated',no_default_fallback=True,prospective_amendment1='data/metadata/E942_amendment1.json',owned_failures_v1_v2_v3_preserved_not_actual_P0_partials=True,full_fresh_actual_final_path_qualified=True,no_render_testillustration_or_native_admission=True,selected_runtime_fingerprints_not_full_environment_or_CA_store=True))
print('E942 sourcefree v4 PASS, failed editions preserved, current PDF text scope frozen before first source.')
