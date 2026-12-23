from pathlib import Path
import sys,subprocess,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E984_io as io
from tools.E984_runtime import snapshot
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for p,h in r['local_input_hash_bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification_v2.json');o=io.read(io.BASE+'/outer_qualification.json')
assert q['status']==o['status']=='PASS'and q['algorithm_qualification']['exhaustive_binary_pairs']==3969 and q['summary_qualification']['status']=='PASS'and q['runtime_qualification']['status']=='PASS'and len(q['frame_cases'])>=30 and len(q['fresh_full_outer_flows'])==4 and len(q['real_both_position_partial_controls'])==6 and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_refused']and q['standalone_success']and len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
presentation=io.BASE+'/qualification/presentation';intent=io.read(presentation+'/intent.json');ret=io.read(presentation+'/tool_return.json');assert ret['exit_code']==0 and ret['output'].encode('ascii')==io.local(intent['path']).read_bytes()and len(ret['output'])==4096 and io.sha(intent['path'])==intent['SHA256']
tags=['OP_E984_'+suffix+('_v2'if suffix in ['stage_preparation','qualification']else'_v1')for suffix in ['registration','code_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]
for tag in tags:io.guard(tag)
for p in ['run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
io.write(io.BASE+'/final_config.json',dict(version='E984_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E984.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E984*'),('data/metadata','E984*'),('results/E984','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
assert not(set(r['local_input_hash_bindings'])&paths)
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);fd=io.local('logs/stage_dispatch/'+tag)
 if fd.is_dir():paths.update(p.relative_to(R).as_posix()for p in fd.iterdir()if p.is_file())
ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=b''.join(p.encode()+b'\0'for p in sorted(paths)),capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode())
assert sum(io.local(p).stat().st_size for p in paths)<32*2**20;runtime=snapshot()
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E984_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},local_input_hash_bindings=r['local_input_hash_bindings'],raw_local_inputs_not_staged_and_not_clone_available=True,runtime_files=runtime['selected_files'],selected_runtime_snapshot=runtime,before_actual_historical_UTF8_alignment=True,not_physical_or_abbreviation_or_native_evidence=True))
print('E984 exact alignment and all report branches frozen; raw cache local-only and excluded from release paths.')
