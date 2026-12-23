from pathlib import Path
import sys,hashlib,ast,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E876_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');release=io.read(io.BASE+'/qualification_release.json');assert q['status']==release['status']=='PASS' and q['source_free'] and q['all_query_and_handle_adapters_FAKE_no_real_device_calls'] and len(q['logical_worker_cases'])==12 and len(q['real_staged_driver_cases'])==5 and q['all_owned_children_ended'] and release['actual_device_functions_NOT_CALLED'] and release['all_owned_children_ended']
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
for x in io.read('data/metadata/E876_release_support_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_SHA256'] and io.sha(x['destination'])==x['destination_SHA256']
tags=['E876_registration_v1','OP_E876_sources_v1','OP_E876_runtime_identity_v1','E876_qualification_v1','E876_release_v1','OP_E876_release_support_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json','cache/E876','results/E875/v1/run/synthetic_probe.safetensors','data/metadata/E855_code_freeze.json','results/E855/v1/run','results/E855/v1/independent_audit.json','data/metadata/E873_preregistration.json']+io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']+io.read('data/metadata/E872_process_partial.json')['original_missing_paths']:assert not io.local(p).exists(),p
assert list(io.local('results/E867/v1/reading').iterdir())==[]
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E876_STATIC_FTFY_VERSION_AND_NULL_DEVICE_PROTOCOL.md','tools/register_E876.py','logs/storage_resume_2026_10_03/E876_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
op='results/operations/E876_runtime_identity_20261019';identity=io.read(op+'/identity.json');assert identity['no_device_probe_or_target_imports'] and identity['all_owned_children_ended'];runtime={f['path']:f for f in io.read('data/metadata/E875_code_freeze.json')['runtime_files']}
for f in identity['runtime_files']+release['runtime_files']:
 if f['path']in runtime:assert runtime[f['path']]['sha256']==f['sha256']
 runtime[f['path']]=f
for f in runtime.values():assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E876*'),('data/metadata','E876*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for base in [io.local(io.BASE),io.local(op)] for p in base.rglob('*') if p.is_file()]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
io.write('data/metadata/E876_code_freeze.json',dict(utc=io.now(),before_actual_ftfy_static_analysis_and_device_probe=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=[runtime[k] for k in sorted(runtime)],selected_fingerprints_not_complete_OS_attestation=True,sourcefree_cases=q['case_count'],logical_worker_cases=12,staged_failures=5,release_cases=release['case_count'],qualification_device_adapters_FAKE_and_ABI_declarations_only=True,reused_E865_reader5_process3_gate10_not_fresh=True,source_version_scope_not_runtime_or_effect_proof=True,exact_device_identity_type_before_any_synthetic_sink_write=True));print(json.dumps(dict(bindings=len(paths),runtime=len(runtime),cases=q['case_count'],logical=12,staged=5,release=release['case_count'])))
