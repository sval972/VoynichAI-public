from pathlib import Path
import sys,subprocess,hashlib,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E861_io as io
reg=io.read(io.REG)
for filename in [io.REG,'data/metadata/E861_preimport_inventory_amendment_v2.json','data/metadata/E861_preimport_inventory_amendment_v3.json']:
 for p,h in io.read(filename)['bindings'].items():assert io.sha(p)==h,p
for row in io.read('data/metadata/E861_preimport_inventory_amendment_v2.json')['original_failure_preserved']:assert io.sha(row['preserved'])==row['preserved_SHA256']
for row in io.read('data/metadata/E861_preimport_inventory_amendment_v3.json')['source_free_inventory_v2_failure_preserved']:assert io.sha(row['preserved'])==row['preserved_SHA256']
for row in io.read('data/metadata/E861_support_build_manifest.json')['adapters']:assert io.sha(row['source'])==row['source_sha256'] and io.sha(row['destination'])==row['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['no_target_imports_or_numeric_runtime_observations'] and len(q['actual_staged_driver_cases'])==8 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5
for n in ['','_v2','_v3']:
 v=io.read(io.BASE+'/inventory_qualification'+n+'/qualification.json');assert v['status']=='PASS' and v['source_free']
b=io.read(io.BASE+'/qualification/release/qualification.json');assert b['status']=='PASS' and b['source_free']
numeric=io.read(io.BASE+'/qualification/numeric_runtime/qualification.json');assert numeric['status']=='PASS' and numeric['source_free'] and len(numeric['actual_numeric_runtime_identities'])==2
manifest=io.read(io.BASE+'/payload_inventory_v3/artifact_manifest.json')
for p,h in manifest['bindings'].items():assert io.sha(p)==h,p
inventory=io.read(io.BASE+'/payload_inventory_v3/inventory.json');assert inventory['known_current_RECORD_mismatches']==30 and inventory['reused_completed_Torch_torchvision_profiles_not_fresh_global_replay'] and inventory['no_target_import_environment_change_or_model'] and len(inventory['profiles'])==4
tags=['E861_registration_v1','E861_inventory_amendment_v2','E861_inventory_amendment_v3','E861_inventory_qualification_v1','E861_inventory_qualification_v2','E861_inventory_qualification_v3','OP_E861_inventory_build_v2','OP_E861_inventory_diagnostic_v2','OP_E861_payload_inventory_v3','OP_E861_build_v1','E861_qualification_v1','E861_release_qualification_v1','E861_numeric_runtime_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for tag in ['OP_E861_payload_inventory_v1','OP_E861_payload_inventory_v2']:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json',io.BASE+'/payload_inventory/inventory.json',io.BASE+'/payload_inventory_v2/inventory.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E861_LOCAL_CPU_NUMERIC_READINESS_PROTOCOL.md','tools/register_E861.py','logs/storage_resume_2026_10_03/E861_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
amendment_commits={}
for version in [2,3]:
 p='data/metadata/E861_preimport_inventory_amendment_v'+str(version)+'.json';c=subprocess.run(['git','log','-1','--format=%H','--',p],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert subprocess.run(['git','show',c+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes();amendment_commits[str(version)]=c
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E861*'),('experiments','E861*'),('data/metadata','E861*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+t+s for t in tags+['OP_E861_payload_inventory_v1','OP_E861_payload_inventory_v2'] for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for v in b['actual_module_identities']:
 for f in v['selected_runtime_files']:runtime[f['path']]=f
for v in numeric['actual_numeric_runtime_identities']:
 for f in v['runtime_files']:runtime[f['path']]=f
for f in runtime.values():assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E861_code_freeze.json',dict(utc=io.now(),before_actual_target_imports_or_numeric_runtime_observations=True,registration_commit=commit,four_git_show_byte_checks=True,prospective_inventory_amendment_commits=amendment_commits,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),selected_current_payload_inventory_SHA256=io.sha(io.BASE+'/payload_inventory_v3/inventory.json'),selected_payload_files=inventory['unique_payload_files'],selected_payload_bytes=inventory['total_payload_bytes'],two_preimport_inventory_failures_preserved_not_actual_P0_partials=True,known_RECORD_mismatches=30,cause_UNKNOWN=True,older_completed_Torch_torchvision_profile_hash_snapshots_not_fresh_global_replay=True,not_full_transitive_OS_DLL_publisher_or_security_attestation=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count']+b['case_count'],payload_files=inventory['unique_payload_files'],payload_bytes=inventory['total_payload_bytes'],registration_commit=commit)))
