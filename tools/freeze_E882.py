from pathlib import Path
import sys,ast,json,hashlib,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E882_io as io
reg=io.read(io.REG)
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
assert reg['sequence_length']==5 and reg['sequence_cap']==16 and reg['string_scalar_cap']==256 and reg['integer_max']==4294967295 and reg['actual_query_calls_per_worker']==1 and reg['worker_timeout']==30 and reg['total_deadline']==90 and reg['summary_scalar_cap']==8000
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS' and q['source_free'] and q['actual_getwindowsversion_query_calls']==0 and q['fake_providers_only'] and q['all_owned_children_ended'] and len(q['staged_failures'])==5
for p,h in q['reused_bindings'].items():assert io.sha(p)==h,p
for a in io.read('data/metadata/E882_release_support_manifest.json')['adapters']:assert io.sha(a['source'])==a['source_SHA256'] and io.sha(a['destination'])==a['destination_SHA256']
tags=['E882_registration_v1','OP_E882_release_support_v1','E882_qualification_v1']
for tag in tags:
 g=io.read('logs/storage_resume_2026_10_03/'+tag+'_guard.json');assert g['worker_returncode']==0 and not g['storage_events'] and not g['stop_reason']
for p in [io.BASE+'/run',io.BASE+'/launch_permit.json',io.BASE+'/reading','cache/E882']:assert not io.local(p).exists(),p
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,check=True,text=True).stdout.strip()
for p in [io.REG,'experiments/E882_BUILTIN_WINDOWS_VERSION_OBSERVATION_PROTOCOL.md','tools/register_E882.py','logs/storage_resume_2026_10_03/E882_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=list(reg['bindings'])+[io.REG]+[p.relative_to(R).as_posix() for folder,pat in [('tools','*E882*'),('data/metadata','E882*')] for p in (R/folder).glob(pat) if p.is_file()]+[p.relative_to(R).as_posix() for p in io.local(io.BASE).rglob('*') if p.is_file() and p.suffix not in ['.pyc','.pyo']]
paths+=['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/E865_reader.py','tools/E865_io.py','tools/E856_release_gate_contract.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v5.py','tools/research_checkpoint_helpers_scoped_v4.py','tools/E877_policy.py']+['logs/storage_resume_2026_10_03/'+tag+s for tag in tags for s in ['.log','_guard.json']];paths=sorted(set(paths))
for p in paths:
 if p.startswith('tools/') and p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime=io.read('data/metadata/E876_code_freeze.json')['runtime_files']
for f in runtime:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E882_code_freeze.json',dict(utc=io.now(),before_actual_OS_version_queries=True,registration_commit=commit,four_git_show_registration_byte_checks=True,bindings={p:io.sha(p) for p in paths},runtime_files=runtime,qualification_cases=q['case_count'],staged_failures=5,reused_E865_reader5_process3_gate10_NOTfresh=True,builtin_sys_file_not_assumed=True,one_API_query_per_actual_worker_and_none_in_final=True));print(json.dumps(dict(status='FROZEN',bindings=len(paths),runtime_files=len(runtime),cases=q['case_count'])))
