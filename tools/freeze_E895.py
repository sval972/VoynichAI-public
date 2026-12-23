from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E895_io as io
from tools.E895_schema import verify,validate_required,canonical
r=io.read(io.REG);cm=io.read('data/metadata/E895_configuration_completion.json');aux=io.read('data/metadata/E895_auxiliary_inputs.json');original=io.read(r['original_configuration_path']);completed=io.read(r['completed_configuration_path']);verify(original,completed,r['declared_additions']);validate_required(completed,cm['required_production_keys']);assert canonical(completed)==cm['completed_semantic_SHA256']and r['protocol_path']in r['bindings']
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for s in r['sources']:assert io.identity(io.local(s['path']),r['source_byte_cap'])=={k:s[k]for k in ['bytes','SHA256']}
for p,h in {**r['artifact_bindings'],**aux['original_run_provenance_bindings'],**aux['inventory_metadata_bindings']}.items():assert io.sha(p)==h,p
b=r['BPE_asset'];assert io.identity(Path(b['path']),2**21)=={k:b[k]for k in ['bytes','SHA256']};assert not(R/'cache/E895').exists()and io.local(io.BASE).is_dir()and all(not io.local(io.BASE+'/'+p).exists()for p in ['run','reading','launch_permit.json','independent_audit.json'])
checks={k:io.read(io.BASE+'/'+p)for k,p in [('schema_math','qualification_schema_math.json'),('stages','qualification_stages.json'),('release','qualification_release.json')]};assert all(q['status']=='PASS'and q['actual_role_payloads_BPEbody_model_or_scores']==0 for q in checks.values())and len(checks['stages']['staged_failures'])==5 and checks['stages']['all_owned_children_ended']
for p,h in checks['stages']['reused_bindings'].items():assert io.sha(p)==h,p
tags=['OP_E895_identity_preparation_v1','E895_registration_v1','OP_E895_configuration_preparation_v1','OP_E895_auxiliary_preparation_v1','OP_E895_support_v1','E895_schema_math_qualification_v1','E895_stages_qualification_v1','E895_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E895.py','logs/storage_resume_2026_10_03/E895_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E894_code_freeze.json');tools=[p for p in prior['bindings']if p.startswith(('tools/','src/'))]
for p in tools:assert io.sha(p)==prior['bindings'][p],p
extra=['tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py'];paths=list(r['bindings'])+list(r['artifact_bindings'])+list(aux['original_run_provenance_bindings'])+list(aux['inventory_metadata_bindings'])+tools+extra+[io.REG]+[p.relative_to(R).as_posix()for folder,pat in [('tools','*E895*'),('data/metadata','E895*')]for p in(R/folder).glob(pat)if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(io.BASE).rglob('*')if p.is_file()and p.suffix not in ['.pyc','.pyo']]
for tag in tags:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E882_code_freeze.json')['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E895_code_freeze.json',dict(utc=io.now(),completed_freeze_guard_tag='OP_E895_freeze_v1',before_actual_retained_scoring_or_first_score_disclosure=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p)for p in paths},runtime_files=runtime,qualification_counts={k:q['case_count']for k,q in checks.items()},sourcefree_staged_failure_count=5,original_configuration_unchanged_only_new_derivative=True,original_E893_NOT_READY_preserved=True,no_new_model_sourcepixel_or_native_use=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),counts={k:q['case_count']for k,q in checks.items()})))
