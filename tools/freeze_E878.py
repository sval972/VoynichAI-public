from pathlib import Path
import sys,ast,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E878_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and len(q['staged_failures'])==5 and q['both_analyzers_run_with_open_stat_resolve_readlink_forbidden'] and q['all_owned_children_ended'] and q['reused_E865_reader5_process3_gate10_not_fresh']
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
adapters=io.read('data/metadata/E878_release_support_manifest.json')['adapters']
for a in adapters:assert io.sha(a['source'])==a['source_SHA256'] and io.sha(a['destination'])==a['destination_SHA256']
tags=['E878_registration_v1','E878_qualification_v1','OP_E878_release_support_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
assert not io.local(io.BASE+'/run').exists() and not io.local(io.BASE+'/launch_permit.json').exists() and not (R/'cache/E878').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E878_RETAINED_RUNTIME_LEDGER_DIAGNOSIS_PROTOCOL.md','tools/register_E878.py','logs/storage_resume_2026_10_03/E878_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E878*'),('data/metadata','E878*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v5.py','tools/research_checkpoint_helpers_scoped_v4.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E876_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E878_code_freeze.json',dict(utc=io.now(),before_actual_metadata_workers=True,registration_commit=commit,four_git_show_registration_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_cases=q['case_count'],staged_failures=5,reused_E865_reader5_process3_gate10_not_fresh=True,reference_no_producer_import=True,no_target_payload_reads_or_software_imports=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),cases=q['case_count'])))
