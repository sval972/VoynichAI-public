from pathlib import Path
import sys,hashlib,subprocess,ast,json,ssl
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR162_io as io
from tools.LR162_contract import PACKAGES,URLS
reg=io.read(io.REG);assert reg['packages']==[dict(index=i,name=n,version=v,URL=URLS[i],filename=f) for i,(n,v,f) in enumerate(PACKAGES)]
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for row in io.read('data/metadata/LR162_support_build_manifest.json')['adapters']:assert io.sha(row['source'])==row['source_sha256'] and io.sha(row['destination'])==row['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['real_network_requests']==0 and q['fresh_network_authorization_contract_checks'] and q['unchanged_HTTPResponse_framing_tests']==13 and len(q['actual_staged_driver_cases'])==10 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5
tags=['LR162_registration_v1','OP_LR162_build_v1','LR162_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.RAW,io.BASE+'/independent_audit.json',io.BASE+'/reading',io.BASE+'/launch_permit.json','data/metadata/LR162_network_permission.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/LR162_PINNED_DEPENDENCY_METADATA_PROTOCOL.md','tools/register_LR162.py','logs/storage_resume_2026_10_03/LR162_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*LR162*'),('experiments','LR162*'),('data/metadata','LR162*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]+list(reg['bindings'])
paths+=['src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tests/test_http_entity_retention.py','tools/E781_contract.py','tools/E781_reference.py','tools/E844_io.py','tools/E843_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/LR161_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/LR162_code_freeze.json',dict(utc=io.now(),before_actual_GETs=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,OpenSSL_version=ssl.OPENSSL_VERSION,selected_fingerprints_not_complete_OS_or_trust_store_inventory=True,reused_selected_runtime_paths_freshly_rehashed=True,no_package_bytes_install_runtime_model_or_native=True,requires_separate_completed_committed_release_launch_gate=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
