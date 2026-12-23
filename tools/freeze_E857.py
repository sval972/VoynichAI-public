from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E857_io as io
from tools.E857_contract import ASSET
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert (reg['URL'],reg['filename'],reg['expected_size'],reg['expected_SHA256'])==(ASSET['URL'],ASSET['filename'],ASSET['expected_size'],ASSET['expected_SHA256'])
for x in io.read('data/metadata/E857_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['actual_native_binary_fixtures'])==3 and len(q['actual_staged_driver_cases'])==10 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5 and q['real_network_requests']==0
tags=['E857_registration_v1','OP_E857_build_v1','E857_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.RAW,io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/metadata/E857_network_permission.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E857_OPENCLIP_WHEEL_BYTE_ACQUISITION_PROTOCOL.md','tools/register_E857.py','logs/storage_resume_2026_10_03/E857_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E857*'),('experiments','E857*'),('data/metadata','E857*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]+list(reg['bindings'])
paths += ['src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tools/E844_io.py','tools/E843_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+t+s for t in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for scope in ['E850','LR161']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
io.write('data/metadata/E857_code_freeze.json',dict(utc=io.now(),before_actual_GET=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),selected_fingerprints_not_complete_OS_crypto_or_truststore_inventory=True,reused_selected_runtime_paths_freshly_rehashed=True,Python_vs_native_certutil_SHA256_only=True,native_hash_top_level_owned=True,no_ZIP_parse_code_install_model_or_native=True,requires_separate_completed_committed_release_launch_gate=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
