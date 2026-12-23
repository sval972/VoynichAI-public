from pathlib import Path
import sys,ast,subprocess,json,hashlib,struct,os
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E932_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/final_control_qualification.json')
assert q['status']==z['status']=='PASS'and q['both_full_fresh_post_hook_import_paths_qualified']and q['all_owned_children_ended']and z['all_owned_children_ended']
assert len(q['real_actor_partial_controls'])==6 and len(q['audit_negative_controls'])==6 and len(q['outer_controls'])==3 and len(q['auditor_corruption_controls'])==5 and len(z['fresh_full_final_contract_refusals'])==4 and len(z['full_final_disagreement_and_corruption'])==2
tags=['OP_E932_f80r_preparation_v1','OP_E932_review_completion_v1','OP_E932_registration_v1','OP_E932_qualification_v1','OP_E932_final_control_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
expected=dict(page=r['page'],group=r['group'],label={'none':['80r']},url=r['URL'],canvas_id=r['canvas_id'],source_path=r['source_path'],SHA256=r['expected_source_SHA256'],bytes=r['expected_source_bytes'],width=r['expected_dimensions'][0],height=r['expected_dimensions'][1],mask=r['old_envelope'],eligible_groups=['f69','f80','f88','f95'])
io.write('data/metadata/E932_actual_case.json',dict(metadata_paths=r['metadata_inputs'],metadata_SHA256={k:r['bindings'][p]for k,p in r['metadata_inputs'].items()},entity_path=r['source_path'],expected=expected,audit_probe=''))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E932.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E932*'),('data/metadata','E932*'),('results/E932','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
assert r['source_path']not in paths
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable};no_file=[]
for m in [json,hashlib,struct,os]:
 p=getattr(m,'__file__',None)
 if type(p)is str and Path(p).is_file():runtime.add(p)
 else:no_file.append(m.__name__)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E932_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],no_file_modules=no_file,selected_runtime_fingerprints_not_full_environment=True,before_actual_encoded_image_entity_verification=True,actual_image_entity_not_yet_opened_or_hashed=True,post_hook_full_fresh_import_path_qualified=True,owned_expected_corruption_missing_final_not_original_P0_partial=True,no_source_view_permission=True))
print('E932 qualified code/metadata/case/runtime frozen; actual encoded entity not opened or hashed.')
