from pathlib import Path
import sys,ast,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E900_io import preserve
preserve();reg='data/metadata/E900_preregistration.json';r=read(reg)
for p,h in {**r['bindings'],**r['source_bindings']}.items():assert sha(p)==h,p
cfg=read('data/metadata/E900_worker_runtime_profile.json')
for p,h in cfg['allowed_tool_files'].items():assert sha(p)==h,p
checks=['qualification_math.json','qualification_runtime_v1.json','qualification_decoders_v4.json','qualification_controller.json','qualification_anonymity_release.json']
for p in checks:assert read('results/E900/v1/'+p)['status']=='PASS'
assert all(not local(p).exists()for p in ['results/E900/v1/run','results/E900/v1/tickets','results/E900/v1/reading','results/E900/v1/launch_permit.json','cache/E900'])
tags=['OP_E900_identity_preparation_v1','OP_E900_registration_v1','OP_E900_runtime_input_preparation_v1','OP_E900_math_qualification_v1','OP_E900_runtime_qualification_v1','OP_E900_decoder_qualification_v4','OP_E900_controller_qualification_v1','OP_E900_anonymity_release_qualification_v1']
for tag in tags:
 g=read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
commit=subprocess.run(['git','log','-1','--format=%H','--',reg],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [reg,r['protocol_path'],'tools/register_E900.py','logs/storage_resume_2026_10_03/OP_E900_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==local(p).read_bytes()
prior=read('data/metadata/E895_code_freeze.json');reused=[p for p in prior['bindings']if p.startswith(('tools/','src/'))]
for p in reused:assert sha(p)==prior['bindings'][p],p
paths=list(r['bindings'])+list(r['source_bindings'])+list(cfg['allowed_tool_files'])+reused+[reg,'tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v8_stream.py','logs/allowance_window_change_20261020.json','tools/record_allowance_window_change_20261020_OP.py']
for folder,pattern in [('tools','*E900*'),('data/metadata','E900*'),('results/E900','*')]:paths +=[p.relative_to(R).as_posix()for p in local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo']]
for tag in tags+['OP_E900_decoder_qualification_v1','OP_E900_decoder_qualification_v2','OP_E900_decoder_qualification_v3']:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(local(p).read_text(encoding='utf8'))
runtime=read('data/metadata/E895_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
write('data/metadata/E900_code_freeze.json',dict(utc=now(),completed_freeze_guard_tag='OP_E900_freeze_v1',registration_commit=commit,four_git_show_byte_checks=True,bindings={p:sha(p)for p in paths},runtime_files=runtime,before_real_weight_load_or_replay=True,qualification_results=checks,failed_qualification_editions_preserved=True,core_worker_profile_unchanged_after_positive_runtime_qualification=True,original_E893_NOT_READY_E895_PASS_and_E899_missing_originals_preserved=True,budget_window_changed_no_agent_reset_and_no_next_experiment_without_user_answer=True))
print('E900 qualified code/runtime/input mapping frozen before real weight load or replay')
