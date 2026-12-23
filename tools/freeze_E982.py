from pathlib import Path
import sys,subprocess,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E982_io as io
from tools.E982_runtime import snapshot
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json')
assert q['status']==o['status']=='PASS'and len(q['cases'])>=50 and q['CRC_known_vector']and len(q['bounded_native_controls'])==3 and len(q['fresh_full_outer_flows'])==4 and len(q['real_both_position_partial_controls'])==6 and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_refused']and q['standalone_success']and len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
presentation=io.BASE+'/qualification/presentation';intent=io.read(presentation+'/intent.json');ret=io.read(presentation+'/tool_return.json')
assert ret['exit_code']==0 and ret['output'].encode('ascii')==io.local(intent['path']).read_bytes()and len(ret['output'])==4096 and io.sha(intent['path'])==intent['SHA256']
io.write(presentation+'/qualification.json',dict(status='PASS',actual_original_exec_return_preserved=True,output_exact_4096_ASCII=True,tool_return_SHA256=io.sha(presentation+'/tool_return.json'),owned_only=True,no_E981_replay=True))
tags=['OP_E982_registration_v2','OP_E982_code_preparation_v1','OP_E982_stage_preparation_v1','OP_E982_presentation_preparation_v1']+['OP_E982_'+s+'_v1'for s in ['build','qualification','outer_qualification']]
for tag in tags:io.guard(tag)
for p in ['run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
io.write(io.BASE+'/final_config.json',dict(version='E982_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E982_v2.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E982*'),('data/metadata','E982*'),('results/E982','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);fd=io.local('logs/stage_dispatch/'+tag)
 if fd.is_dir():paths.update(p.relative_to(R).as_posix()for p in fd.iterdir()if p.is_file())
ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=b''.join(p.encode()+b'\0'for p in sorted(paths)),capture_output=True)
assert ignored.returncode in [0,1]and not ignored.stdout
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode())
assert sum(io.local(p).stat().st_size for p in paths)<16*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E982_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},selected_runtime_snapshot=snapshot(),before_actual_decompression=True,actual_bodies_opaque_DEVELOPMENT=True,no_text_or_corpus_admission=True))
print('E982 independent byte checks and small real-tool presentation frozen before actual decompression.')
