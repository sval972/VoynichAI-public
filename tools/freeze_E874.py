from pathlib import Path
import sys,hashlib,ast,subprocess,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E874_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for x in io.read('data/metadata/E874_support_build_manifest.json')['adapters']:assert io.sha(x['source'])==x['source_SHA256'] and io.sha(x['destination'])==x['destination_SHA256']
q=io.read(io.BASE+'/qualification_inventory.json');boundary=io.read(io.BASE+'/qualification_inventory_boundaries.json');cache=io.read(io.BASE+'/qualification_cache_order.json');assert q['status']==boundary['status']==cache['status']=='PASS' and q['source_free'] and len(q['staged_driver_cases'])==6 and cache['case_count']==12 and cache['excluded_cache_filesystem_resolve_stat_lstat_open_attempts']==0 and boundary['reparse_injected_lstat_not_real_OS_link'] and boundary['oversize_document_not_read']
for p,h in cache['reused_bindings'].items():assert io.sha(p)==h
old=io.read('results/E865/v1/qualification.json');batch=io.read('results/E865/v1/qualification_batch.json');assert old['status']==batch['status']=='PASS' and len(old['actual_reader_cases'])==5 and len(old['real_owned_process_controls'])==3 and len(batch['release_gate_cases'])==10
walk=io.read(io.BASE+'/qualification_walks.json');assert walk['status']=='PASS' and walk['source_free'] and len(walk['mechanism_tests'])==2 and all(x['strict_reduction'] and x['new_E874_realpath_calls']<=x['synthetic_paths']+1 for x in walk['mechanism_tests'])
tags=['E874_registration_v1','OP_E874_build_v1','OP_E874_freeze_support_v1','E874_inventory_qualification_v1','E874_boundaries_v1','E874_cache_order_v1','E874_walks_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['stop_reason'] and not g['storage_events']
for p in [io.BASE+'/run',io.BASE+'/reading',io.BASE+'/launch_permit.json',io.BASE+'/independent_audit.json']+io.read('data/metadata/E870_process_partial.json')['original_runtime_missing_paths']:assert not io.local(p).exists(),p
assert list(io.local('results/E867/v1/reading').iterdir())==[]
for path in io.read('data/metadata/E872_process_partial.json')['original_missing_paths']:assert not io.local(path).exists(),path
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E874_ORDERED_REPARSE_WALK_CURRENT_PAYLOAD_INVENTORY_PROTOCOL.md','tools/register_E874.py','logs/storage_resume_2026_10_03/E874_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG,'results/E865/v1/qualification.json','results/E865/v1/qualification_batch.json']+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E874*'),('data/metadata','E874*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file()]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E870_inventory_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E874_code_freeze.json',dict(utc=io.now(),before_actual_current_noncache_payload_inventory=True,registration_commit=commit,four_git_show_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,selected_fingerprints_not_complete_OS_security_or_publisher_attestation=True,reused_E871_lexical36_E865_reader5_controls3_gate10_not_fresh_reexecution=True,generated_cache_excluded_before_target_filesystem_access=True,inherited_E872_unused_v1_template_preserved_in_original_scope_only=True,actual_summary_preparer='tools/prepare_E874_reading_v2.py'));print(json.dumps(dict(bindings=len(paths),runtime=len(runtime),inventory_cases=q['case_count'],boundary_cases=len(boundary['cases']),cache_cases=cache['case_count'],walk_cases=walk['case_count'],mechanisms=walk['mechanism_tests'])))
