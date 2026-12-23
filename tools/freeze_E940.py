from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re,ssl,urllib.request,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E940_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
c=io.read('data/metadata/E940_preexecution_clarification.json');assert io.sha(c['clarification'])==c['clarification_SHA256']and c['before_implementation_qualification_or_source']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['network_requests']==0 and q['all_owned_children_ended']and len(q['real_metadata_partial_controls_BOTH_positions'])==6 and len(q['real_request_partial_final_controls'])==3 and q['headerless_failure_full_final_pass']and q['body_clock_refusal']
tags=['OP_E940_DBLP_preparation_v1','OP_E940_metadata_review_v1','OP_E940_registration_v1','OP_E940_clarification_v1','OP_E940_implementation_v1','OP_E940_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
for scope in ['E937','E939']:
 assert all(not io.local(p).exists()for p in io.read('data/metadata/'+scope+'_exposure_log.json')['conditional_original_missing_paths'])
assert list(io.local('results/E939/v1/run/metadata').iterdir())==[]and not io.local('results/E917/v1/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E940.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes(),p
paths=set(r['bindings'])|{io.REG,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E940*'),('data/metadata','E940*'),('results/E940','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
paths.add('experiments/E940_PREEXECUTION_CLARIFICATION.md')
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable}|{module.__file__ for module in [json,hashlib,datetime,re,ssl,urllib.request,urllib.parse]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E940_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_exact_DBLP_request=True,complete_shared_actual_final_path_qualified=True,first_actual_exec_context='require_escalated',no_default_context_fallback=True,shared_JSON_URL_OS_agent_source_not_independent_historical_truth=True,selected_runtime_fingerprints_not_full_environment_or_TLS_CA_store=True))
print('E940 qualified DBLP rules/capture/fullfinal frozen before first approved-context request.')
