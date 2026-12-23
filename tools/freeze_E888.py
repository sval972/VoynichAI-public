from pathlib import Path
import sys,json,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E888_io as io
from tools.E888_preflight import check
reg=io.read(io.REG);layout=check()
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
w=reg['weight_source'];assert io.identity(io.local(w['path']),w['source_byte_cap'])=={k:w[k] for k in ['bytes','SHA256']};assert reg['protocol_path']in reg['bindings'] and reg['safe_load_kwargs']==dict(weights_only=True,map_location='cpu',mmap=False) and reg['strict_load_kwargs']==dict(strict=True,assign=False) and reg['expected_state_keys']==302 and reg['expected_total_numel']==149620737
checks={k:io.read(io.BASE+'/'+name) for k,name in [('schema','qualification_schema.json'),('software','qualification_software.json'),('tiny_runtime','qualification_tiny_runtime.json'),('stages','qualification_stages_v2.json'),('release','qualification_release.json')]};assert all(c['status']=='PASS' for c in checks.values()) and checks['schema']['actual_ViT_constructions_or_weightloads']==0 and checks['tiny_runtime']['actual_E887_weightloads_or_ViT_constructions']==0 and checks['tiny_runtime']['unsafe_marker_absent'] and checks['tiny_runtime']['zero_audit_denials'] and checks['tiny_runtime']['all_owned_children_ended'] and len(checks['stages']['staged_failures'])==5 and checks['stages']['all_owned_children_ended']
for p,h in checks['stages']['reused_bindings'].items():assert io.sha(p)==h,p
tags=['E888_registration_v1','E888_schema_qualification_v1','E888_software_qualification_v1','E888_tiny_qualification_v1','E888_stages_qualification_v2','E888_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
bad=io.read('logs/storage_resume_2026_10_03/E888_stages_qualification_v1_guard.json');assert bad['worker_returncode']==1 and not bad['storage_events'] and not bad['stop_reason']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,reg['protocol_path'],'tools/register_E888.py','logs/storage_resume_2026_10_03/E888_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E883_code_freeze.json');toolpaths=[p for p in prior['bindings'] if p.startswith(('tools/','src/'))]
for p in toolpaths:assert io.sha(p)==prior['bindings'][p],p
extra=['tools/prepare_frozen_scope_stage_OP_v2.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/stage_completed_scope_OP_v5_stream.py','tools/checkpoint_selected_scopes_target1_v7_stream.py'];paths=list(reg['bindings'])+toolpaths+extra+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E888*'),('data/metadata','E888*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
for tag in tags+['E888_stages_qualification_v1']:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E882_code_freeze.json')['runtime_files']
for f in runtime:assert io.identity(Path(f['path']))['SHA256']==f['sha256']
io.write('data/metadata/E888_code_freeze.json',dict(utc=io.now(),completed_freeze_guard_tag='OP_E888_freeze_v1',before_actual_weightload_or_ViTconstruction=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_counts={k:c['case_count'] for k,c in checks.items()},tiny_lane_real_fixed_Torch_imports_and_API_calls=checks['tiny_runtime']['real_adapter_API_queries'],sourcefree_staged_failure_count=5,initial_owned_fixture_collision_and_role_split_preserved=True,aggregate_formatter_whitelist_refinement_before_actual=True,actual_layout=layout,no_inference_control_or_native_admission=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),counts={k:c['case_count'] for k,c in checks.items()})))
