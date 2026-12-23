from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E869_io as io
reg=io.read(io.REG)
for path,h in reg['bindings'].items():assert io.sha(path)==h,path
for x in io.read('data/metadata/E869_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_SHA256'] and io.sha(x['destination'])==x['destination_SHA256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_staged_driver_cases'])==10 and q['reused_E867_archive40_E865_reader5_controls3_gate10_not_fresh'] and not q['actual_overlay_root_created'] and q['no_actual_source_archive_extracted'] and q['no_target_execution_or_requests'] and q['all_owned_children_ended']
for path,h in q['reused_qualification_bindings'].items():assert io.sha(path)==h,path
tags=['E869_registration_v1','OP_E869_history_v1','OP_E869_build_v1','E869_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert io.local('results/E867/v1/reading').is_dir() and list(io.local('results/E867/v1/reading').iterdir())==[]
for path in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json',reg['overlay_root'],'data/metadata/E867_reading_input.json','data/raw/external_methods/E865/05/wcwidth-0.2.13-py2.py3-none-any.whl','results/E865/v1/run/05/native_SHA256_launch.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(path).exists(),path
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for path in [io.REG,'experiments/E869_SEVEN_WHEEL_PROJECT_OVERLAY_PROTOCOL.md','tools/register_E869.py','logs/storage_resume_2026_10_03/E869_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
paths=[path.relative_to(R).as_posix() for folder,pattern in [('tools','*E869*'),('experiments','E869*'),('data/metadata','E869*')] for path in (R/folder).glob(pattern) if path.is_file()]+[path.relative_to(R).as_posix() for path in io.local(io.BASE).rglob('*') if path.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for path in paths:
 if path.endswith('.py'):ast.parse(io.local(path).read_text(encoding='utf8'),filename=path)
runtime=io.read('data/metadata/E867_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E869_code_freeze.json',dict(utc=io.now(),before_actual_overlay_construction=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={path:io.sha(path) for path in paths},runtime_files=runtime,actual_overlay_root_absent=True,selected_fingerprints_not_complete_OS_security_or_publisher_inventory=True,reused_E867_E865_qualification_not_fresh_reexecution=True,original_E867_capstop_and_absences_unchanged=True,no_target_execution_request_resolver_or_existing_site_mutation=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),cases=q['case_count'],registration_commit=commit)))
