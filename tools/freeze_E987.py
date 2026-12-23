from pathlib import Path
import sys,subprocess,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E987_io as io
from tools.E987_runtime import snapshot
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification_v2.json');o=io.read(io.BASE+'/outer_qualification.json')
assert q['status']==o['status']=='PASS'and len(q['content_and_header_tests'])>=35 and len(q['source_request_tests'])>=9 and len(q['fresh_full_outer_flows'])==4 and len(q['real_both_position_partial_controls'])==6 and q['real_actor_disagreement']and q['missing_source_precedence_verified']and q['report_qualification']['status']==q['runtime_qualification']['status']=='PASS'and len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
presentation=io.BASE+'/qualification/presentation';i=io.read(presentation+'/intent.json');t=io.read(presentation+'/tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
tags=['OP_E987_registration_v2','OP_E987_code_preparation_v2','OP_E987_stage_preparation_v3','OP_E987_qualification_v2']+['OP_E987_'+s+'_v1'for s in ['build','outer_qualification','presentation_preparation']]
for tag in tags:io.guard(tag)
for p in ['run','independent_audit.json','launch_permit.json','reading','tool_intent.json','source_controller_terminal.json']:assert not io.local(io.BASE+'/'+p).exists()
private=io.read(io.SOURCE)['private_root'];assert not io.local(private).exists()
ignore=subprocess.run(['git','check-ignore','--no-index',private+'/0/entity.bin'],cwd=R,capture_output=True);assert ignore.returncode==0
io.write(io.BASE+'/final_config.json',dict(version='E987_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E987_v2.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E987*'),('data/metadata','E987*'),('results/E987','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E987_registration_v1','OP_E987_code_preparation_v1','OP_E987_stage_preparation_v1','OP_E987_stage_preparation_v2','OP_E987_qualification_v1']:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);fd=io.local('logs/stage_dispatch/'+tag)
 if fd.is_dir():paths.update(p.relative_to(R).as_posix()for p in fd.iterdir()if p.is_file())
ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=b''.join(p.encode()+b'\0'for p in sorted(paths)),capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode())
assert sum(io.local(p).stat().st_size for p in paths)<48*2**20;runtime=snapshot()
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E987_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},local_input_hash_bindings={},raw_sources_local_only_not_release_staged=True,runtime_files=runtime['selected_files'],selected_runtime_snapshot=runtime,before_actual_source_requests=True,no_source_body_print_or_role_admission=True))
print('E987 exact two-object intake and technical nonpass closure frozen before any request; private raw cache excluded.')
