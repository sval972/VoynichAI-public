from pathlib import Path
import sys,ast,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E879_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert reg['exact_file_count']==len(reg['exact_source_paths'])==len(reg['exact_relative_paths'])==52 and reg['per_file_cap']==16777216 and reg['aggregate_source_cap']==67108864
q=io.read(io.BASE+'/qualification.json');s=io.read(io.BASE+'/qualification_streaming_addendum.json');assert q['status']==s['status']=='PASS' and q['source_free'] and s['source_free'] and len(q['staged_failures'])==5 and q['all_owned_children_ended'] and s['all_owned_children_ended'] and s['precise_short_write_accounting_changed_before_freeze'] and q['reused_E865_reader5_process3_gate10_and_E874_walks_not_fresh']
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
for a in io.read('data/metadata/E879_support_manifest.json')['adapters']:assert io.sha(a['source'])==a['source_SHA256'] and io.sha(a['destination'])==a['destination_SHA256']
tags=['E879_registration_v1','OP_E879_support_v1','E879_qualification_v1','E879_streaming_addendum_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/launch_permit.json','cache/E879',reg['raw_snapshot_root']]:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E879_EXACT_UNADMITTED_PATH_CURRENT_BYTE_SNAPSHOT_PROTOCOL.md','tools/register_E879.py','logs/storage_resume_2026_10_03/E879_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E879*'),('data/metadata','E879*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v5.py','tools/research_checkpoint_helpers_scoped_v4.py','tools/E874_producer.py','tools/E874_reference.py','tools/E874_path_producer.py','tools/E874_path_reference.py','tools/E871_producer.py','tools/E871_reference.py','tools/E871_io.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E876_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E879_code_freeze.json',dict(utc=io.now(),before_actual_52source_metadata_or_body_reads=True,registration_commit=commit,four_git_show_registration_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_cases=q['case_count'],streaming_addendum_cases=s['case_count'],staged_failures=5,reused_E865_reader5_process3_gate10_and_E874_walks_not_fresh=True,no_target_imports_historical_backfill_or_publisher_claim=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),cases=q['case_count'],streaming_addendum=s['case_count'])))
