from pathlib import Path
import sys,json,hashlib,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E880_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert len(reg['profiles'])==31 and len(reg['primary_imports'])==11 and reg['combined_index_count']==15825 and reg['process_event_cap']==reg['frame_prefix_cap']==32 and reg['human_frame_prefix_cap']==8 and reg['summary_scalar_cap']==24000
checks={name:io.read(io.BASE+'/qualification_'+name+'.json') for name in ['controls','observe','stages','byte_redaction_addendum']};assert all(v['status']=='PASS' and v['source_free'] for v in checks.values());assert checks['controls']['cache_checks']==3 and checks['controls']['audit_case_count']==9 and len(checks['controls']['actual_owned_control_children'])==4 and checks['controls']['all_owned_children_ended'] and checks['observe']['actual_owned_control_children']==1 and checks['observe']['all_owned_children_ended'] and len(checks['stages']['real_staged_driver_cases'])==5 and checks['stages']['all_owned_children_ended'] and checks['byte_redaction_addendum']['all_owned_children_ended']
for p,h in checks['stages']['reused_bindings'].items():assert io.sha(p)==h,p
cache=io.BASE+'/qualification/controls/cache';made=io.read(cache+'/make.json')['value'];assert hashlib.sha256(Path(made['cache_path']).read_bytes()).hexdigest()==io.sha(cache+'/poisoned_cache_fixture.pyc.bin')==made['cache_SHA256']
tags=['E880_registration_v1','OP_E880_support_v1','E880_observe_v1','E880_controls_v1','E880_stages_v1','E880_byte_redaction_addendum_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E880']:assert not io.local(p).exists(),p
inventory=io.inventory();assert len(inventory['unique_files'])==15825
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E880_INSTRUMENTED_BLOCKED_PROCESS_RUNTIME_DIAGNOSIS_PROTOCOL.md','tools/register_E880.py','logs/storage_resume_2026_10_03/E880_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E880*'),('data/metadata','E880*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
paths+=[p for p in io.read('data/metadata/E877_code_freeze.json')['bindings'] if p.startswith('tools/')]+['tools/E877_policy.py','tools/E877_null_sink.py','tools/E876_null_producer.py','tools/E876_null_reference.py','tools/research_checkpoint_helpers_scoped_v5.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E876_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E880_code_freeze.json',dict(utc=io.now(),before_actual_target_imports=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,combined_index_SHA256=reg['combined_index_SHA256'],combined_index_count=15825,qualification_counts={k:v.get('case_count',v.get('audit_case_count')) for k,v in checks.items()},owned_control_children=5,staged_failures=5,reused_E877_algorithm56_release16_nullchanged38_E865reader5_process3_gate10_NOTfresh=True,synthetic_ignored_cache_exact_tracked_bin_archive_verified=True,diagnosis_not_full_runtime_readiness_or_old_E877_attribution=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),qualifications={k:v.get('case_count',v.get('audit_case_count')) for k,v in checks.items()})))
