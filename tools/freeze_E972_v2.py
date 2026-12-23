from pathlib import Path
import sys,ast,subprocess,json,hashlib,re,datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E972_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json')
assert q['status']=='PASS'and q['owned_synthetic_only']and q['network_requests']==0
assert len(q['cases'])>=40 and len(q['fresh_full_driver_entries'])==4 and len(q['injected_real_owned_actor_partial_controls'])==6
assert q['standalone_success_control'] and q['full_final_write_and_strict_reread_qualified'] and len(q['strict_JSON_refusals'])==4
tags=['OP_E972_code_preparation_v1','OP_E972_stage_preparation_v2','OP_E972_registration_v1','OP_E972_build_v1','OP_E972_qualification_v1','OP_E972_outer_qualification_v2']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/raw').exists()and not io.local(io.BASE+'/tool_intent.json').exists()
z=io.read(io.BASE+'/outer_qualification.json');assert z['status']=='PASS'and len(z['fresh_full_outer_entries'])==4 and len(z['failed_or_missing_or_deadline_and_no_replacement_controls'])==5 and z['same_exact_outer_script']and z['preexisting_config_never_overwritten']and z['all_owned_children_ended']
io.write(io.BASE+'/final_config.json',dict(version='E972_IMMUTABLE_OUTER_V1',source=io.BASE+'/raw/0.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E972.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths={'tools/close_web_locator_scope_OP_v7.py',io.BASE+'/final_config.json'}|set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E918_controller.py','tools/E918_io.py'}
for folder,pattern in [('tools','*E972*'),('data/metadata','E972*'),('results/E972','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for tag in ['OP_E972_registration_v1']:
 paths.update('logs/storage_resume_2026_10_03/'+tag+suffix for suffix in ['.log','_guard.json'])
for tag in tags:
 folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
payload=b''.join(p.encode()+b'\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,re,datetime]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E972_freeze_v2',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_source_access=True,exact_capture_code='data/metadata/E972_capture_code.js.txt',full_driver_final_qualification_passed=True,selected_runtime_fingerprints_not_full_environment=True,remote_tool_backend_not_fingerprinted=True))
print('E972 code/query/capture/qualified final frozen before source access.')
