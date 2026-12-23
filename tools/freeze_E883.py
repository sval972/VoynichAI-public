from pathlib import Path
import sys,json,hashlib,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E883_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert len(reg['profiles'])==31 and len(reg['primary_imports'])==11 and reg['combined_index_count']==15825 and reg['summary_scalar_cap']==24000 and reg['adapter_call_cap']==4 and 'caller_module'not in reg
assert reg['caller_callline']==414 and reg['caller_firstline']==385 and reg['original_function_firstline']==262 and reg['expected_adapter_return']==['','','10.0.19041']
checks={k:io.read(io.BASE+'/'+p) for k,p in [('adapter','qualification_adapter_v3.json'),('stages','qualification_stages_v2.json'),('controls','qualification_controls.json')]};assert all(c['status']=='PASS' and c['source_free'] for c in checks.values()) and checks['adapter']['real_API_queries']==checks['adapter']['real_platform_slot_changes']==0 and len(checks['stages']['real_staged_driver_cases'])==5 and checks['stages']['all_owned_children_ended'] and checks['controls']['cache_checks']==3 and checks['controls']['audit_case_count']==9 and len(checks['controls']['actual_owned_control_children'])==4 and checks['controls']['all_owned_children_ended']
for p,h in checks['stages']['reused_bindings'].items():assert io.sha(p)==h,p
tags=['E883_registration_v1','OP_E883_support_v1','E883_adapter_v2','E883_adapter_v3','E883_stages_v1','E883_stages_v2','E883_controls_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
failed=io.read('logs/storage_resume_2026_10_03/E883_adapter_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and not failed['stop_reason']
assert 'FileNotFoundError' in io.local('logs/storage_resume_2026_10_03/E883_adapter_v1.log').read_text(encoding='utf8')
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E883']:assert not io.local(p).exists(),p
assert len(io.inventory()['unique_files'])==15825
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E883_SCOPED_NO_SHELL_VERSION_ADAPTER_CPU_PROTOCOL.md','tools/register_E883.py','logs/storage_resume_2026_10_03/E883_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
prior=io.read('data/metadata/E880_code_freeze.json')
for p,h in prior['bindings'].items():assert io.sha(p)==h,p
paths=list(reg['bindings'])+list(prior['bindings'])+['data/metadata/E880_code_freeze.json',io.REG,'tools/research_checkpoint_helpers_scoped_v5.py']+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E883*'),('data/metadata','E883*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
for tag in tags+['E883_adapter_v1']:paths+=['logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']]
paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=prior['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
source=Path(reg['platform_source_path']);assert source.stat().st_size==reg['platform_source_bytes'] and hashlib.sha256(source.read_bytes()).hexdigest()==reg['platform_source_SHA256']
io.write('data/metadata/E883_code_freeze.json',dict(utc=io.now(),before_actual_target_imports_or_real_adapter=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_counts={k:v.get('case_count',v.get('audit_case_count')) for k,v in checks.items()},owned_control_children=4,staged_failures=5,initial_failed_result_write_preserved=True,stage_time_refinement_additive_editions=True,reused_E880_observer_E882_API_E877_algorithms_release_null_E865_reader_process_gate_NOTfresh=True,configured_variant_not_unmodified_runtime=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),counts={k:v.get('case_count',v.get('audit_case_count')) for k,v in checks.items()})))
