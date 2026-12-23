from pathlib import Path
import sys,ast,subprocess,json,hashlib,re,datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E974_io as io
from tools.E974_claim_entry import actual_paths
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');assert q['status']==o['status']=='PASS'and len(q['cases'])>=40 and len(q['claim_cases'])>=25 and len(q['fresh_full_outer_flows'])==6 and len(q['injected_real_owned_actor_partial_controls'])==12 and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_key_refused']and len(o['cases'])==12 and o['all_owned_children_ended']
tags=['OP_E974_registration_v1','OP_E974_code_preparation_v1','OP_E974_stage_preparation_v1','OP_E974_qualification_v1','OP_E974_outer_qualification_v1']
for t in tags:io.guard(t)
assert not io.local('logs/storage_resume_2026_10_03/OP_E974_build_v1_guard.json').exists()
for p in ['raw','window','reading','claims','human_claim_ledger.json','independent_audit.json','tool_intent.json']:assert not io.local(io.BASE+'/'+p).exists()
assert not io.local('data/metadata/E974_human_decisions.json').exists()
io.write(io.BASE+'/window_config.json',dict(source_path=io.BASE+'/raw/0.json',tool_plan_path='data/metadata/E974_tool_plan.json'));io.write(io.BASE+'/claim_entry_config.json',actual_paths())
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E974.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E974*'),('data/metadata','E974*'),('results/E974','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
payload=b''.join(p.encode()+b'\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
assert sum(io.local(p).stat().st_size for p in paths)<24*2**20
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,re,datetime]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E974_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_source_access=True,actual_build_reserved_after_source_capture=True,exact_capture_code='data/metadata/E974_capture_code.js.txt',full_two_phase_outer_qualification_passed=True,selected_runtime_fingerprints_not_full_environment=True,remote_tool_backend_not_fingerprinted=True));print('E974 two-phase implementation/configs frozen before the record open.')
