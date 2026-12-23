from pathlib import Path
import sys,hashlib,subprocess,ast,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E868_io as io
from tools.E868_tooling import verify_all
reg=io.read(io.REG)
for path,h in reg['bindings'].items():assert io.sha(path)==h,path
for x in io.read('data/metadata/E868_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_SHA256'] and io.sha(x['destination'])==x['destination_SHA256']
for name in ['library','graph']:
 adapter=io.read('data/metadata/E868_'+name+'_qualification_v2_adapter.json');assert io.sha(adapter['source'])==adapter['source_SHA256'] and io.sha(adapter['destination'])==adapter['destination_SHA256']
failure=io.read('data/metadata/E868_library_source_free_failure_v1.json')
for row in failure['preserved']:assert io.sha(row['preserved'])==row['preserved_SHA256']
failure=io.read('data/metadata/E868_graph_source_free_failure_v1.json')
for row in failure['preserved_code_guards']:assert io.sha(row['preserved'])==row['preserved_SHA256']
for path,h in failure['original_fixture_results_retained_in_place'].items():assert io.sha(path)==h,path
lib=io.read(io.BASE+'/qualification_libraries_v2.json');q=io.read(io.BASE+'/qualification_graphs_v2.json');assert lib['status']==q['status']=='PASS' and lib['source_free'] and q['source_free'] and lib['both_versions_agree'] and not lib['actual_source_requirement_evaluation'] and not q['actual_source_requirement_evaluation'] and len(q['actual_staged_driver_cases'])==7 and q['derived_summary_cap_refused'] and q['reused_E865_reader5_controls3_gate10_not_fresh']
for path,h in q['reused_qualification_bindings'].items():assert io.sha(path)==h,path
tags=['E868_registration_v1','OP_E868_build_v1','OP_E868_preserve_library_failure_v1','OP_E868_library_qualification_build_v2','E868_library_qualification_v2','OP_E868_preserve_graph_failure_v1','OP_E868_graph_qualification_build_v2','E868_graph_qualification_v2']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
failed=['E868_library_qualification_v1','E868_graph_qualification_v1']
for tag in failed:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
assert io.local('results/E867/v1/reading').is_dir() and list(io.local('results/E867/v1/reading').iterdir())==[]
for path in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json',io.BASE+'/qualification_libraries.json',io.BASE+'/qualification_graphs.json','data/metadata/E867_reading_input.json','data/raw/external_methods/E865/05/wcwidth-0.2.13-py2.py3-none-any.whl','results/E865/v1/run/05/native_SHA256_launch.json','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json']:assert not io.local(path).exists(),path
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip();assert len(commit)==40
for path in [io.REG,'experiments/E868_EXPLICIT_DEPENDENCY_CLOSURE_PROTOCOL.md','tools/register_E868.py','logs/storage_resume_2026_10_03/E868_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes()
paths=[path.relative_to(R).as_posix() for folder,pattern in [('tools','*E868*'),('experiments','E868*'),('data/metadata','E868*')] for path in (R/folder).glob(pattern) if path.is_file()]+[path.relative_to(R).as_posix() for path in io.local(io.BASE).rglob('*') if path.is_file()]+list(reg['bindings'])
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E781_contract.py','tools/E781_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags+failed for s in ['.log','_guard.json']];paths=sorted(set(paths))
for path in paths:
 if path.endswith('.py'):ast.parse(io.local(path).read_text(encoding='utf8'),filename=path)
runtime={}
for scope in ['E864','E867']:
 for f in io.read('data/metadata/'+scope+'_code_freeze.json')['runtime_files']:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
verify_all();io.write('data/metadata/E868_code_freeze.json',dict(utc=io.now(),before_actual_source_requirement_evaluation=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={path:io.sha(path) for path in paths},runtime_files=list(runtime.values()),tooling_and_candidate_original_bytes_freshly_verified=True,selected_fingerprints_not_complete_OS_transitive_or_publisher_inventory=True,reused_E865_reader_controls_releasegate_not_fresh=True,original_source_free_failures_preserved=True,original_E867_capstop_and_absences_unchanged=True,no_request_install_target_import_weights_model_native=True));print(json.dumps(dict(files=len(paths),runtime=len(runtime),manual_library_cases=lib['case_count'],graph_cases=q['case_count'],registration_commit=commit)))
