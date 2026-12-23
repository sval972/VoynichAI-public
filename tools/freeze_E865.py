from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E865_io as io,E865_contract as p
reg=io.read(io.REG)
for path,h in reg['bindings'].items():assert io.sha(path)==h,path
assert reg['assets']==p.ASSETS and sum(a['expected_size'] for a in p.ASSETS)==3930099
for x in io.read('data/metadata/E865_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_native_binary_fixtures'])==3 and len(q['actual_staged_driver_cases'])==10 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5 and q['real_network_requests']==0
b=io.read(io.BASE+'/qualification_batch.json');assert b['status']=='PASS' and b['source_free'] and len(b['actual_staged_batch_cases'])==7 and b['fresh_HTTPResponse_framing_tests']==13 and len(b['release_gate_cases'])==10 and b['real_network_requests']==0
tags=['E865_registration_v1','OP_E865_history_v1','OP_E865_build_v1','E865_item_qualification_v1','E865_batch_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for path in [io.BASE+'/run',io.RAW,io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/metadata/E865_network_permission.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(path).exists(),path
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for path in [io.REG,'experiments/E865_SIX_DEPENDENCY_WHEEL_BYTES_PROTOCOL.md','tools/register_E865.py','logs/storage_resume_2026_10_03/E865_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
paths=[path.relative_to(R).as_posix() for folder,pattern in [('tools','*E865*'),('experiments','E865*'),('data/metadata','E865*')] for path in (R/folder).glob(pattern) if path.is_file()]+[path.relative_to(R).as_posix() for path in io.local(io.BASE).rglob('*') if path.is_file()]+list(reg['bindings'])
paths+=['src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tests/test_http_entity_retention.py','tools/E844_io.py','tools/E843_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for path in paths:
 if path.endswith('.py'):ast.parse(io.local(path).read_text(encoding='utf8'),filename=path)
runtime={}
for scope in ['E857','LR162']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
io.write('data/metadata/E865_code_freeze.json',dict(utc=io.now(),before_actual_GETs=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={path:io.sha(path) for path in paths},runtime_files=list(runtime.values()),selected_fingerprints_not_complete_OS_crypto_or_truststore_inventory=True,reused_selected_runtime_paths_freshly_rehashed=True,Python_vs_native_certutil_SHA256_only=True,native_hash_top_level_owned=True,no_ZIP_parse_code_install_model_native=True,requires_separate_completed_committed_release_launch_gate=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),item_cases=q['case_count'],batch_cases=b['case_count'],registration_commit=commit)))
