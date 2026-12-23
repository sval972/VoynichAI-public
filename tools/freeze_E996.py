from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E996_io as io
from tools.E996_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');assert q['status']==o['status']=='PASS'and len(q['fresh_full_outer_flows'])==6 and len(q['real_both_position_partial_controls'])==6 and len(q['real_disagreement_controls'])==3 and q['report_qualification']['status']==q['runtime_qualification']['status']=='PASS'and len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
b=io.read(io.BASE+'/release_order_qualification.json');assert b['status']=='PASS'and b['batch']['status']=='PASS'and b['strict_terminal_order_controls']==4
presentation=io.BASE+'/qualification/presentation';i=io.read(presentation+'/intent.json');t=io.read(presentation+'/tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
tags=['OP_E996_'+v+'_v1'for v in ['registration','code_preparation','release_order_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]
for tag in tags:io.guard(tag)
for name in ['run','independent_audit.json','launch_permit.json','reading','final_config.json']:assert not io.local(io.BASE+'/'+name).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E996.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|set(io.read('data/metadata/E995_code_freeze.json')['bindings'])|{io.REG,'tools/E989_release_classification.py','results/E989/v1/release_classification_qualification.json','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E996*'),('data/metadata','E996*'),('experiments','E996*'),('results/E996','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+v for v in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<r['scope_storage_cap'];classification=classify(paths,R);rt=snapshot()
io.write(io.BASE+'/final_config.json',dict(version='E996_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'));paths.add(io.BASE+'/final_config.json');classification=classify(paths,R)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E996_freeze_v1',registration_commit=commit,bindings=classification['bindings'],active_executable_code_paths=classification['active_executable_code_paths'],inert_hashed_artifact_paths=classification['inert_hashed_artifact_paths'],local_input_hash_bindings={},runtime_files=rt['selected_files'],selected_runtime_snapshot=rt,before_first_actual_native_and_resource_cache_decoding=True,declared_fresh_reused_native_TRAIN_analysis=True,no_validation_final_or_image_input=True))
print('E996 first native test frozen, original E995 scientific algorithms and missing outputs preserved.')
