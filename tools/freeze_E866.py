from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E866_io as io,E866_contract as p
reg=io.read(io.REG)
for path,h in reg['bindings'].items():assert io.sha(path)==h,path
assert (reg['expected_size'],reg['expected_SHA256'],reg['filename'])==(p.ASSET['expected_size'],p.ASSET['expected_SHA256'],p.ASSET['filename'])
for x in io.read('data/metadata/E866_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_staged_driver_cases'])==8 and q['reused_E865_native3_HTTP13_reader5_controls3_releasegate10_not_fresh'] and not q['actual_source_receipt_or_body_semantic_parse'] and q['new_requests']==0
for path,h in q['reused_qualification_bindings'].items():assert io.sha(path)==h,path
tags=['E866_registration_v1','OP_E866_build_v1','E866_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for path in [io.BASE+'/run',io.RAW,io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/raw/external_methods/E865/05/wcwidth-0.2.13-py2.py3-none-any.whl','results/E865/v1/run/05/native_SHA256_launch.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(path).exists(),path
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for path in [io.REG,'experiments/E866_RETAINED_WCWIDTH_BYTE_AUDIT_PROTOCOL.md','tools/register_E866.py','logs/storage_resume_2026_10_03/E866_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
paths=[path.relative_to(R).as_posix() for folder,pattern in [('tools','*E866*'),('experiments','E866*'),('data/metadata','E866*')] for path in (R/folder).glob(pattern) if path.is_file()]+[path.relative_to(R).as_posix() for path in io.local(io.BASE).rglob('*') if path.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for path in paths:
 if path.endswith('.py'):ast.parse(io.local(path).read_text(encoding='utf8'),filename=path)
runtime=io.read('data/metadata/E865_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E866_code_freeze.json',dict(utc=io.now(),before_actual_source_audit_nativeworker=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={path:io.sha(path) for path in paths},runtime_files=runtime,selected_fingerprints_not_complete_OS_crypto_or_truststore_inventory=True,reused_selected_runtime_paths_freshly_rehashed=True,reused_E865_qualification_not_fresh_reexecution=True,original_E865_negative_and_absences_unchanged=True,no_request_archive_parse_install_model_native=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),cases=q['case_count'],registration_commit=commit)))
