from pathlib import Path
import sys,json,hashlib,ast,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E877_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert (len(reg['profiles']),len(reg['primary_imports']),len(reg['ordered_canonical_sites']))==(31,11,4)
ftfy=[p for p in reg['primary_imports'] if p['module']=='ftfy'];assert len(ftfy)==1 and ftfy[0]['version']=='6.1.3' and ftfy[0]['code_version_expectation']=='6.1.2' and ftfy[0]['SHA256']=='5eec193c5cf2be9e037e404ae6201442f5b31c1813d3d9825a3d71101abfe0bc'
checks={name:io.read(io.BASE+'/qualification_'+name+'.json') for name in ['controls','algorithms','stages','release_contracts','changed_contracts','seal_support']}
assert all(x['status']=='PASS' and x['source_free'] for x in checks.values())
assert checks['controls']['cache_checks']==3 and checks['controls']['audit_case_count']==9 and len(checks['controls']['actual_owned_control_children'])==4 and checks['controls']['all_owned_children_ended'] and checks['algorithms']['hand_expected_ASCII_IDs_and_F32_bytes'] and len(checks['stages']['real_staged_driver_cases'])==5 and checks['stages']['all_owned_children_ended'] and checks['stages']['reused_E865_reader5_process3_gate10_not_fresh'] and checks['release_contracts']['explicit_compressed_hash_control_added']
for p,h in checks['stages']['reused_bindings'].items():assert io.sha(p)==h,p
cache=io.BASE+'/qualification/controls/cache';made=io.read(cache+'/make.json')['value'];assert hashlib.sha256(Path(made['cache_path']).read_bytes()).hexdigest()==io.sha(cache+'/poisoned_cache_fixture.pyc.bin')==made['cache_SHA256']
tags=['E877_registration_v1','OP_E877_support_v1','OP_E877_amend_v1','E877_changed_contracts_v1','E877_controls_v1','E877_algorithms_v1','E877_stages_v1','E877_release_contracts_v1','OP_E877_seal_support_v1','E877_seal_support_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
absent=[io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E877','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json','data/metadata/E873_preregistration.json','results/E875/v1/run/synthetic_probe.safetensors']+io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']+io.read('data/metadata/E872_process_partial.json')['original_missing_paths']
assert all(not io.local(p).exists() for p in absent) and list(io.local('results/E867/v1/reading').iterdir())==[]
inventory=io.inventory();digest=hashlib.sha256(json.dumps(inventory['unique_files'],sort_keys=True,separators=(',',':'),ensure_ascii=True).encode('ascii')).hexdigest();assert digest==reg['canonical_unique_index_SHA256']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E877_SEPARATE_VERSION_NULL_SINK_RUNTIME_PROTOCOL.md','tools/register_E877.py','logs/storage_resume_2026_10_03/E877_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E877*'),('data/metadata','E877*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
paths+=[p for p in io.read('data/metadata/E875_code_freeze.json')['bindings'] if p.startswith('tools/')]+['tools/research_checkpoint_helpers_scoped_v5.py','tools/research_checkpoint_helpers_scoped_v4.py','tools/E876_null_producer.py','tools/E876_null_reference.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E876_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E877_code_freeze.json',dict(utc=io.now(),before_actual_target_imports_or_device_calls=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_complete_OS_security_or_publisher_attestation=True,current_inventory_source=reg['inventory_source'],current_inventory_source_SHA256=reg['inventory_source_SHA256'],canonical_current_index_SHA256=digest,no_third_global_payload_hash_replay=True,qualification_counts={k:v.get('case_count',v.get('audit_case_count')) for k,v in checks.items()},actual_control_children=4,staged_failures=5,reused_E865_reader5_process3_gate10_not_fresh=True,synthetic_ignored_cache_exact_tracked_bin_archive_verified=True,source_cache_prefixes_before_research_imports=True,old_E875_value_unknown_negative_and_absent_probe_preserved=True,null_sink_preopen_checks_not_atomic_actual_Python_handle_attestation=True))
print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),qualifications={k:v.get('case_count',v.get('audit_case_count')) for k,v in checks.items()})))
