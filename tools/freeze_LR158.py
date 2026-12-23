from pathlib import Path
import sys,ast,hashlib,json,subprocess,ssl,http.client,urllib.request,_ssl,_hashlib,shutil
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import LR158_io as io
from tools.LR158_preflight import validate
reg=io.read('data/metadata/LR158_preregistration.json');assert validate(reg,io.read('logs/storage_resume_2026_10_03/LR158_registration_v1_guard.json'),io.read('logs/storage_resume_2026_10_03/LR158_qualification_v1_guard.json'))
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['negative_final_branches_qualified'] and q['real_network_requests']==0 and q['unchanged_HTTPResponse_framing_tests']==13 and len(q['actual_staged_driver_cases'])==6 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5
for p in [io.BASE+'/run',io.RAW,io.BASE+'/independent_audit.json',io.BASE+'/reading','data/metadata/LR158_network_permission.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--','data/metadata/LR158_preregistration.json'],cwd=R,check=True,capture_output=True,text=True).stdout.strip();assert len(commit)==40
for p in ['data/metadata/LR158_preregistration.json','experiments/LR158_PINNED_WEIGHT_FILE_METADATA_PROTOCOL.md','tools/register_LR158.py','logs/storage_resume_2026_10_03/LR158_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,check=True,capture_output=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*LR158*.py')]+['src/corpus/http_entity_retention.py','src/corpus/retained_transfer.py','tests/test_http_entity_retention.py','tools/E781_contract.py','tools/E781_reference.py','tools/E844_io.py','tools/E843_io.py','tools/LR154_reference.py','tools/run_with_storage_base_guard_v4.py','data/metadata/LR158_preregistration.json','experiments/LR158_PINNED_WEIGHT_FILE_METADATA_PROTOCOL.md']
paths += ['logs/storage_resume_2026_10_03/'+t+x for t in ['LR158_registration_v1','LR158_qualification_v1'] for x in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
paths += ['tools/inventory_bioclip_local_software_OP.py','reports/BIOCLIP_LOCAL_SOFTWARE_INVENTORY_NOTE.md','logs/storage_resume_2026_10_03/OP_bioclip_software_inventory_v1.log','logs/storage_resume_2026_10_03/OP_bioclip_software_inventory_v1_guard.json']
paths += [p.relative_to(R).as_posix() for p in (R/'results/operations/bioclip_software_inventory_20261019').rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
files=[Path(sys.executable),Path(shutil.which("git"))]+[Path(m.__file__) for m in [ssl,http.client,urllib.request,json,_ssl,_hashlib]]
for pattern in ['libssl*.dll','libcrypto*.dll']:files+=list((Path(sys.executable).parent/'DLLs').glob(pattern))
runtime=[dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(set(files))]
io.write('data/metadata/LR158_code_freeze.json',dict(utc=io.now(),before_actual_network=True,registration_commit=commit,registration_commit_verified_by_four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,OpenSSL_version=ssl.OPENSSL_VERSION,selected_fingerprints_not_full_machine_or_trust_store_inventory=True,metadata_only_no_model_or_native_admission=True))
print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
