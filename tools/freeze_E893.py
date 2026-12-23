from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E893_io as io
from tools.E893_preflight import check
reg=io.read(io.REG);ready=check()
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert reg['protocol_path']in reg['bindings']and reg['canonical_design_sha256']=='1c2bb3d672faf6b5378998b7b090c26eb1dfcc28af1f7020741efd6613b180b2'
for s in [*reg['sources'],reg['font_source'],reg['weight_source']]:assert io.identity(io.local(s['path']),reg['weight_source']['source_byte_cap']if s is reg['weight_source']else reg['source_byte_cap'])=={k:s[k]for k in ['bytes','SHA256']}
checks={k:io.read(io.BASE+'/'+p)for k,p in [('math','qualification_math.json'),('stages','qualification_stages_v2.json'),('owned_runtime','qualification_owned_runtime.json'),('release','qualification_release.json')]};assert all(q['status']=='PASS'for q in checks.values())and len(checks['stages']['staged_failures'])==5 and checks['stages']['all_owned_children_ended']and checks['owned_runtime']['zero_audit_denials']and checks['owned_runtime']['all_owned_children_ended']
assert checks['math']['actual_source_control_realprompt_weight_model_use']==0 and checks['release']['actual_source_controls_realprompts_weights_modelinference']==0
assert checks['stages']['actual_source_controls_realprompts_weights_modelinference']==0 and checks['owned_runtime']['actual_source_controls_realprompts_fontparses_weightreads_modelinference']==0
for p,h in checks['stages']['reused_bindings'].items():assert io.sha(p)==h,p
tags=['OP_E893_source_history_preparation_v1','E893_registration_v1','OP_E893_support_v1','E893_math_qualification_v1','OP_E893_fixture_refinement_v1','E893_stages_qualification_v2','OP_E893_implementation_checkpoint_v1','E893_owned_runtime_qualification_v1','OP_E893_runtime_semantics_v1','OP_E893_finite_norms_v1','E893_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events']and not g['stop_reason']
bad=io.read('logs/storage_resume_2026_10_03/E893_stages_qualification_v1_guard.json');assert bad['worker_returncode']==1 and not bad['storage_events']and not bad['stop_reason']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,reg['protocol_path'],'tools/register_E893.py','logs/storage_resume_2026_10_03/E893_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E892_code_freeze.json');toolpaths=[p for p in prior['bindings']if p.startswith(('tools/','src/'))]
for p in toolpaths:assert io.sha(p)==prior['bindings'][p],p
extra=['tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py'];paths=list(reg['bindings'])+toolpaths+extra+[io.REG]+[p.relative_to(R).as_posix()for folder,pat in [('tools','*E893*'),('data/metadata','E893*')]for p in(R/folder).glob(pat)if p.is_file()]+[p.relative_to(R).as_posix()for p in io.local(io.BASE).rglob('*')if p.is_file()and p.suffix not in ['.pyc','.pyo']]
for tag in tags+['E893_stages_qualification_v1']:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E882_code_freeze.json')['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E893_code_freeze.json',dict(utc=io.now(),completed_freeze_guard_tag='OP_E893_freeze_v1',before_actual_source_decode_controls_realprompts_inference=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p)for p in paths},runtime_files=runtime,qualification_counts={k:q['case_count']for k,q in checks.items()},sourcefree_staged_failure_count=5,owned_runtime_real_fixed_imports=checks['owned_runtime']['real_fixed_target_imports'],owned_runtime_no_actual_font_source_or_model=True,initial_fixture_disagreement_preserved_and_additive_v2=True,actual_layout=ready,no_native_or_holdout_admission=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),counts={k:q['case_count']for k,q in checks.items()})))
