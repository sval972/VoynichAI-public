from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E867_io as io
reg=io.read(io.REG)
for path,h in reg['bindings'].items():assert io.sha(path)==h,path
for x in io.read('data/metadata/E867_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_sha256'] and io.sha(x['destination'])==x['destination_sha256']
adapter=io.read('data/metadata/E867_archive_qualification_adapter.json');assert io.sha(adapter['source'])==adapter['source_SHA256'] and io.sha(adapter['destination'])==adapter['destination_SHA256']
aq=io.read(io.BASE+'/qualification_archive.json');q=io.read(io.BASE+'/qualification_metadata.json');assert aq['status']==q['status']=='PASS' and aq['source_free'] and q['source_free'] and aq['no_actual_source_ZIPparse'] and q['no_actual_source_wheel_ZIPparse'] and len(q['actual_staged_driver_cases'])==6 and q['reused_E865_reader5_controls3_gate10_not_fresh']
for path,h in q['reused_qualification_bindings'].items():assert io.sha(path)==h,path
tags=['E867_registration_v1','OP_E867_history_v1','OP_E867_build_v1','OP_E867_archive_qualification_build_v1','E867_archive_qualification_v1','E867_metadata_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for path in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','data/raw/external_methods/E865/05/wcwidth-0.2.13-py2.py3-none-any.whl','results/E865/v1/run/05/native_SHA256_launch.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(path).exists(),path
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for path in [io.REG,'experiments/E867_SIX_WHEEL_ARCHIVE_METADATA_PROTOCOL.md','tools/register_E867.py','logs/storage_resume_2026_10_03/E867_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
paths=[path.relative_to(R).as_posix() for folder,pattern in [('tools','*E867*'),('experiments','E867*'),('data/metadata','E867*')] for path in (R/folder).glob(pattern) if path.is_file()]+[path.relative_to(R).as_posix() for path in io.local(io.BASE).rglob('*') if path.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for path in paths:
 if path.endswith('.py'):ast.parse(io.local(path).read_text(encoding='utf8'),filename=path)
runtime={}
for scope in ['E858','E861']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
io.write('data/metadata/E867_code_freeze.json',dict(utc=io.now(),before_actual_source_ZIPparse=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={path:io.sha(path) for path in paths},runtime_files=list(runtime.values()),selected_fingerprints_not_complete_OS_or_transitive_inventory=True,reused_selected_runtime_paths_freshly_rehashed=True,reused_E865_qualification_not_fresh_reexecution=True,original_E865_negative_absences_E866_edition_unchanged=True,no_request_code_review_extraction_install_target_import_model_native=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),archive_cases=aq['case_count'],metadata_cases=q['case_count'],registration_commit=commit)))
