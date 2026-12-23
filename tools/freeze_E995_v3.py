from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E995_io as io
from tools.E995_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG)
for p,h in dict(r['bindings'],**r['local_input_hash_bindings']).items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');m=io.read(io.BASE+'/math_qualification.json');old=io.read('results/E989/v1/release_classification_qualification.json')
assert q['status']==o['status']==m['status']==old['status']=='PASS'
assert m['teacher_questions']==94080 and len(q['cases'])>=60 and q['reader_cap_refusals']==6
assert q['recorded_validation_final_unknown_TRAIN_roles_and_domain_refused_before_matching']and q['full_input_grid_reference_power_and_old_cache_correspondence']and q['full_ledger_missing_mutation_bytes_and_checkpoint_no_overwrite']and q['owned_driver_complete_censored_metadata']and q['overcap_projection_refused']and q['no_actual_native_or_resource_cache_body_decoded']
assert len(q['fresh_full_outer_flows'])==6 and len(q['real_both_position_partial_controls'])==6 and len(q['real_disagreement_controls'])==3 and q['report_qualification']['status']==q['runtime_qualification']['status']=='PASS'
assert len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
for p,h in m['algorithm_bindings'].items():assert io.sha(p)==h,p
assert old['classification_source_SHA256']==io.sha('tools/E989_release_classification.py')and old['invalid_active_tool_code_refused']and old['invalid_archived_python_retained_and_hashed_without_parse_or_execution']
presentation=io.BASE+'/qualification/presentation';i=io.read(presentation+'/intent.json');t=io.read(presentation+'/tool_return.json');assert t['exit_code']==0 and t['output'].encode('ascii')==io.local(i['path']).read_bytes()and len(t['output'])==4096 and io.sha(i['path'])==i['SHA256']
tags=['OP_E995_'+v+'_v1'for v in ['registration','mathematics_qualification','code_preparation','disclosure_refinement','stage_preparation','build','qualification','outer_qualification','presentation_preparation']]
for tag in tags:io.guard(tag)
failed=io.read('logs/storage_resume_2026_10_03/OP_E995_freeze_v1_guard.json');assert failed['worker_returncode']!=0 and not failed['stop_reason']and not failed['storage_events']
assert not io.local(io.FREEZE).exists()
for name in ['run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+name).exists()
assert io.read(io.BASE+'/final_config.json')==dict(version='E995_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json')
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E995.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E991_io.py','tools/E991_runtime.py','tools/E991_ledger_io.py','tools/E991_input_B.py','tools/E991_qualification_helpers.py','tools/E991_owned_oracle.py','tools/E660_independent_powers.py','src/statistics/carry_copy_shapes.py'}
for folder,pattern in [('tools','*E995*'),('data/metadata','E995*'),('experiments','E995*'),('results/E995','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
assert not(set(r['local_input_hash_bindings'])&paths)
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+v for v in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=b''.join(p.encode()+b'\0'for p in sorted(paths)),capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
paths.update('logs/storage_resume_2026_10_03/OP_E995_freeze_v1'+v for v in ['.log','_guard.json']);paths.update(p.relative_to(R).as_posix()for p in (R/'logs/stage_dispatch/OP_E995_freeze_v1').iterdir()if p.is_file())
paths.update('logs/storage_resume_2026_10_03/OP_E995_freeze_v2'+v for v in ['.log','_guard.json']);paths.update(p.relative_to(R).as_posix()for p in (R/'logs/stage_dispatch/OP_E995_freeze_v2').iterdir()if p.is_file())
classification=classify(paths,R);assert classification['bindings']=={p:io.sha(p)for p in paths};assert sum(io.local(p).stat().st_size for p in paths)<r['scope_storage_cap']-16*2**20;rt=snapshot()
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E995_freeze_v3',registration_commit=commit,bindings=classification['bindings'],active_executable_code_paths=classification['active_executable_code_paths'],inert_hashed_artifact_paths=classification['inert_hashed_artifact_paths'],local_input_hash_bindings=r['local_input_hash_bindings'],runtime_files=rt['selected_files'],selected_runtime_snapshot=rt,before_actual_native_and_resource_cache_decoding=True,declared_fresh_reused_native_TRAIN_analysis=True,no_validation_final_or_image_input=True))
print('E995 qualified last-eligible necessary test frozen before native/resource decoding.')
