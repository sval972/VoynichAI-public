from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E862_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for row in io.read('data/metadata/E862_support_build_manifest.json')['adapters']:assert io.sha(row['source'])==row['source_sha256'] and io.sha(row['destination'])==row['destination_sha256']
for row in io.read('data/metadata/E862_source_free_failure_v1.json')['original_code_and_guards_preserved']:assert io.sha(row['preserved'])==row['preserved_SHA256']
q=io.read(io.BASE+'/qualification_v2.json');assert q['status']=='PASS' and q['source_free'] and q['no_actual_source_metadata_semantic_parse'] and len(q['actual_staged_driver_cases'])==6 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5
b=io.read(io.BASE+'/qualification/release/qualification.json');assert b['status']=='PASS' and b['source_free'] and b['case_count']==10
tags=['E862_registration_v1','OP_E862_build_v1','OP_E862_preserve_failure_v1','OP_E862_qualification_build_v2','E862_qualification_v2','E862_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
g=io.read('logs/storage_resume_2026_10_03/E862_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E862_FIXED_SAFETENSORS_SELECTION_AUDIT_PROTOCOL.md','tools/register_E862.py','logs/storage_resume_2026_10_03/E862_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E862*'),('experiments','E862*'),('data/metadata','E862*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR162_contract.py','tools/LR162_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags+['E862_qualification_v1'] for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for scope in ['E856','LR162']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
io.write('data/metadata/E862_code_freeze.json',dict(utc=io.now(),before_actual_fixed_selection_audit=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),reused_selected_runtime_paths_freshly_rehashed=True,selected_fingerprints_not_complete_stdlib_OS_or_security_inventory=True,original_LR162_negative_and_E862_source_free_failure_preserved=True,no_request_alternative_file_selection_compatibility_or_package_model_native=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count']+b['case_count'],registration_commit=commit)))
