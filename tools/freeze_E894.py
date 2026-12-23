from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E894_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert reg['protocol_path']in reg['bindings']and io.local(io.BASE).is_dir()and not(R/'cache/E894').exists()and all(not io.local(io.BASE+'/'+p).exists()for p in ['run','reading','launch_permit.json','independent_audit.json'])
for s in reg['sources']:assert io.identity(io.local(s['path']),reg['source_byte_cap'])=={k:s[k]for k in ['bytes','SHA256']}
for p,h in reg['artifact_bindings'].items():assert io.sha(p)==h,p
b=reg['BPE_asset'];assert io.identity(Path(b['path']),2**21)=={k:b[k]for k in ['bytes','SHA256']}
q=io.read(io.BASE+'/qualification_v2.json');old=io.read(io.BASE+'/qualification.json');payload=io.read(io.BASE+'/qualification_trace_payload.json');assert q['status']==old['status']==payload['status']=='PASS'and q['actual_E893_traces_BPEbody_model_or_scores']==payload['actual_E893_artifact_traces_or_scores']==0 and len(q['staged_failures'])==5 and q['all_owned_children_ended']
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
tags=['OP_E894_identity_preparation_v1','E894_registration_v1','OP_E894_support_v1','E894_qualification_v1','OP_E894_trace_filter_v1','E894_qualification_v2','E894_payload_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,reg['protocol_path'],'tools/register_E894.py','logs/storage_resume_2026_10_03/E894_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E893_code_freeze.json');tools=[p for p in prior['bindings']if p.startswith(('tools/','src/'))]
for p in tools:assert io.sha(p)==prior['bindings'][p],p
extra=['tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py'];paths=list(reg['bindings'])+list(reg['artifact_bindings'])+tools+extra+[io.REG]+[p.relative_to(R).as_posix()for folder,pat in [('tools','*E894*'),('data/metadata','E894*')]for p in(R/folder).glob(pat)if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(io.BASE).rglob('*')if p.is_file()and p.suffix not in ['.pyc','.pyo']]
for tag in tags:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E882_code_freeze.json')['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E894_code_freeze.json',dict(utc=io.now(),completed_freeze_guard_tag='OP_E894_freeze_v1',before_actual_E893_tracing=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p)for p in paths},runtime_files=runtime,qualification_case_count=q['case_count'],owned_payload_case_count=payload['case_count'],sourcefree_staged_failure_count=5,prior_passed_trace_edition_preserved=True,no_score_disclosure_or_model_native_use=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),cases=q['case_count'],payload_cases=payload['case_count'])))
