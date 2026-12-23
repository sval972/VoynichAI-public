from pathlib import Path
import sys,subprocess,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E989_io as io
from tools.E989_runtime import snapshot
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for p,h in r['local_input_hash_bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');math=io.read('results/E988/v1/math_qualification.json')
assert q['status']==o['status']==math['status']=='PASS'and math['exhaustive_binary_pairs']>=961 and q['math_qualification_SHA256']==io.sha('results/E988/v1/math_qualification.json')and len(q['cases'])>=25 and len(q['fresh_full_outer_flows'])==5 and len(q['real_both_position_partial_controls'])==6 and q['real_actor_disagreement']and q['complete_coordinate_byte_comparator_missing_and_mutation_controls']and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_refused']and q['report_qualification']['status']==q['runtime_qualification']['status']=='PASS'and len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
for p,h in math['algorithm_bindings'].items():assert io.sha(p)==h,p
classification_q=io.read(io.BASE+'/release_classification_qualification.json');assert classification_q['status']=='PASS'and classification_q['invalid_active_tool_code_refused']and classification_q['invalid_archived_python_retained_and_hashed_without_parse_or_execution']and classification_q['all_original_owned_bytes_unchanged']and classification_q['classification_source_SHA256']==io.sha('tools/E989_release_classification.py')
presentation=io.BASE+'/qualification/presentation';i=io.read(presentation+'/intent.json');t=io.read(presentation+'/tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
tags=['OP_E989_'+s+'_v1'for s in ['registration','release_classification_qualification','code_preparation','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]
for tag in tags:io.guard(tag)
for p in ['run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
private=io.read(io.SOURCE)['private_root'];assert not io.local(private).exists();ignore=subprocess.run(['git','check-ignore','--no-index',private+'/producer/forward_u16le.bin'],cwd=R,capture_output=True);assert ignore.returncode==0
io.write(io.BASE+'/final_config.json',dict(version='E989_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E989.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E989*'),('data/metadata','E989*'),('results/E989','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
assert not(set(r['local_input_hash_bindings'])&paths)
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);fd=io.local('logs/stage_dispatch/'+tag)
 if fd.is_dir():paths.update(p.relative_to(R).as_posix()for p in fd.iterdir()if p.is_file())
ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=b''.join(p.encode()+b'\0'for p in sorted(paths)),capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
from tools.E989_release_classification import classify
classes=classify(paths,R);assert set(classes['active_executable_code_paths'])|set(classes['inert_hashed_artifact_paths'])==paths and not(set(classes['active_executable_code_paths'])&set(classes['inert_hashed_artifact_paths']))
assert classes['bindings']=={p:io.sha(p)for p in paths}
assert sum(io.local(p).stat().st_size for p in paths)<16*2**20;rt=snapshot();assert rt['unsigned_short_itemsize']==2
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E989_freeze_v1',registration_commit=commit,bindings=classes['bindings'],active_executable_code_paths=classes['active_executable_code_paths'],inert_hashed_artifact_paths=classes['inert_hashed_artifact_paths'],invalid_archived_data_preserved_not_AST_parsed=True,local_input_hash_bindings=r['local_input_hash_bindings'],raw_inputs_and_numerical_outputs_local_only=True,runtime_files=rt['selected_files'],selected_runtime_snapshot=rt,before_actual_universal_certificate_computation=True,no_chosen_path_character_display_or_physical_admission=True))
print('E989 exact all-optimal certificate frozen before source computation; local-only numerical storage excluded from release.')
