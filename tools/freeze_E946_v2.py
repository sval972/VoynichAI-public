from pathlib import Path
import sys,ast,subprocess,json,hashlib,re,datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E946_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json')
assert q['status']=='PASS'and q['owned_synthetic_only']and q['network_requests']==0
assert len(q['cases'])>=65 and len(q['fresh_full_driver_entries'])==4 and len(q['injected_real_owned_actor_partial_controls'])==6
assert q['standalone_success_control'] and q['full_final_write_and_strict_reread_qualified'] and len(q['strict_JSON_refusals'])==4
tags=['OP_E946_preparation_v1','OP_E946_registration_v1','OP_E946_build_v1','OP_E946_qualification_v1','OP_E946_freezer_preparation_v2']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/raw').exists()and not io.local(io.BASE+'/tool_intent.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E946.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E918_controller.py','tools/E918_io.py'}
for folder,pattern in [('tools','*E946*'),('data/metadata','E946*'),('results/E946','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
paths.update(['logs/storage_resume_2026_10_03/OP_E946_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E946_freeze_v1_guard.json'])
for p in paths:
 if p.endswith('.py') and p!='tools/freeze_E946.py':ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,re,datetime]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E946_freeze_v2',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_search=True,exact_capture_code='data/metadata/E946_capture_code.js.txt',full_driver_final_qualification_passed=True,selected_runtime_fingerprints_not_full_environment=True,remote_tool_backend_not_fingerprinted=True))
print('E946 code/query/capture/qualified final frozen before search.')
