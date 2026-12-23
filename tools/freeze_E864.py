from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E864_io as io
from tools.E864_tooling import verify as verify_tooling
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for row in io.read('data/metadata/E864_support_build_manifest.json')['adapters']:assert io.sha(row['source'])==row['source_sha256'] and io.sha(row['destination'])==row['destination_sha256']
q=io.read(io.BASE+'/qualification_v1.json');assert q['status']=='PASS' and q['source_free'] and q['no_actual_source_metadata_semantic_parse'] and len(q['actual_staged_driver_cases'])==6 and len(q['real_owned_process_controls'])==3 and len(q['actual_reader_cases'])==5
b=io.read(io.BASE+'/qualification/release/qualification.json');assert b['status']=='PASS' and b['source_free'] and b['case_count']==10
tags=['E864_registration_v1','OP_E864_build_v1','E864_qualification_v1','E864_release_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for p in [io.REG,'experiments/E864_STANDARD_TARGET_TAG_SELECTION_PROTOCOL.md','tools/register_E864.py','logs/storage_resume_2026_10_03/E864_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for folder,pattern in [('tools','*E864*'),('experiments','E864*'),('data/metadata','E864*')] for p in (R/folder).glob(pattern) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]+list(reg['bindings'])
paths += [p.relative_to(R).as_posix() for p in io.local('results/operations/packaging263_tooling_identity_20261019').rglob('*') if p.is_file()]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/E781_contract.py','tools/E781_reference.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for scope in ['E861','E862']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
inv=verify_tooling();tt=io.read(io.BASE+'/target_tags.json');assert tt['source_free'] and tt['before_actual_source'] and tt['producer_reference_agree'] and tt['tag_count']==42 and tt['rank2']==['cp312','none','win_amd64']
digest=hashlib.sha256(json.dumps(tt['tags'],ensure_ascii=True,separators=(',',':')).encode('ascii')).hexdigest()
io.write('data/metadata/E864_code_freeze.json',dict(utc=io.now(),before_actual_standard_target_selection=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),analysis_tooling_inventory_SHA256=io.sha(reg['parser_tooling_inventory']),analysis_tooling_current_files_freshly_hashed=len(inv['files']),ordered_target_tag_count=42,ordered_target_tag_SHA256=digest,reused_selected_runtime_paths_freshly_rehashed=True,selected_fingerprints_not_complete_stdlib_OS_or_security_inventory=True,original_LR162_E863_negatives_unchanged=True,no_request_package_bytes_install_runtime_model_native=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count']+b['case_count'],registration_commit=commit,target_tag_SHA256=digest)))
