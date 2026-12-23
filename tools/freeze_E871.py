from pathlib import Path
import sys,hashlib,ast,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E871_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['case_count']>=30 and len(q['actual_staged_driver_cases'])==6 and q['reused_E865_reader5_controls3_gate10_not_fresh'] and q['no_actual_RECORD_classification_or_target_payload_access'] and q['all_owned_children_ended']
for p,h in q['reused_qualification_bindings'].items():assert io.sha(p)==h
tags=['E871_registration_v1','OP_E871_sources_v1','E871_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json']+io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']:assert not io.local(p).exists(),p
assert list(io.local('results/E867/v1/reading').iterdir())==[]
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E871_RETAINED_RECORD_PATH_DIAGNOSIS_PROTOCOL.md','tools/register_E871.py','logs/storage_resume_2026_10_03/E871_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E871*') if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E870_inventory_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E871_code_freeze.json',dict(utc=io.now(),before_actual_retained_RECORD_path_classification=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_complete_OS_security_attestation=True,reused_E865_qualification_not_fresh_reexecution=True,no_referenced_payload_access=True));print(json.dumps(dict(bindings=len(paths),runtime=len(runtime),cases=q['case_count'])))
