from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1010_io as io
from tools.E989_release_classification import classify
r=io.read(io.REG);names=['format','native','selection','local','integrity','integrity_extensions','process','reading_gates_report','reading_order'];qs=[io.read(io.BASE+'/'+n+'_qualification.json')for n in names];assert all(q['status']=='PASS'for q in qs)and len(qs[6]['cases'])==35
for v in [r,*qs]:
 for p,h in v['bindings'].items():assert io.sha(p)==h,p
tree=io.read('data/metadata/E1010_tree_cleanup_qualification_v2.json');assert tree['status']=='PASS'and len(tree['cases'])==2 and all(c['all_measured_ended']for c in tree['cases'])
for p,h in tree['bindings'].items():assert io.sha(p)==h,p
assert not io.local('data/metadata/E1010_tree_cleanup_qualification.json').exists()
failed='logs/storage_resume_2026_10_03/OP_E1010_tree_guard_qualification_v1_guard.json';assert io.read(failed)['worker_returncode']==1
tags=['OP_E1010_registration_v1','OP_E1010_native_context_preparation_v1','OP_E1010_format_qualification_v1','OP_E1010_native_qualification_v1','OP_E1010_local_qualification_v1','OP_E1010_selection_qualification_v1','OP_E1010_integrity_qualification_v1','OP_E1010_integrity_extensions_qualification_v1','OP_E1010_pre_source_progress_v1','OP_E1010_tree_cleanup_registration_v1','OP_E1010_tree_guard_preparation_v1','OP_E1010_tree_guard_v2_preparation','OP_E1010_tree_guard_qualification_v2','OP_E1010_process_qualification_v1','OP_E1010_reading_gates_report_qualification_v1','OP_E1010_reading_order_qualification_v1']
for t in tags:io.guard(t)
for p in ['actual_config.json','run','reading','independent_audit.json','launch_permit.json']:assert not io.local(io.BASE+'/'+p).exists()
s=io.read(io.SPEC);parent=io.read('results/E1007/v1/independent_audit.json');archives=[]
for d,node in zip(s['archives'],parent['projection']['archive_slots']):
 assert io.sha(d['path'])==d['SHA256'];a=dict(d);a.update(expected_directory_count=node['directory']['directory_member_count'],expected_derived_metadata_SHA256=node['directory']['all_derived_members_UTF8_SHA256']);archives.append(a)
from tools.E1010_problem import FIELDS
problem={k:s[k]for k in FIELDS if k not in ['archives']};problem['archives']=archives;assert set(problem)==FIELDS;io.write(io.BASE+'/actual_config.json',dict(problem=problem))
old=io.read('data/metadata/E1009_code_freeze.json');paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'tools/run_with_storage_base_guard_v6_tree.py','tools/run_with_storage_base_guard_v5_tree.py','tools/run_with_storage_base_guard_v4.py','tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','logs/project_state_archives/PROJECT_STATE_pre_E1010_active_implementation_20261022.md','logs/E1010_pre_source_session_progress_v1.md'}
for folder,pattern in [('tools','*E1010*'),('data/metadata','E1010*'),('experiments','E1010*'),('results/E1010','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E1010_tree_guard_qualification_v1','OP_E1010_tree_probe_normal_v1','OP_E1010_tree_probe_stop_v1','OP_E1010_tree_probe_normal_v2','OP_E1010_tree_probe_stop_v2']:
 paths.update(p.relative_to(R).as_posix()for p in(R/'logs/storage_resume_2026_10_03').glob(tag+'*')if p.is_file())
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<64*2**20
runtime={v['path']:v['sha256']for v in qs[1]['selected_runtime_snapshot']['selected_files']}
runtime.update({v['path']:v['SHA256']for v in tree['selected_Win32_runtime_files']});runtime[tree['cleanup_executable']]=tree['cleanup_executable_SHA256']
for p,h in runtime.items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1010_freeze_v1',**classify(paths,R),runtime_files=[dict(path=p,sha256=h)for p,h in sorted(runtime.items())],selected_runtime_snapshot=qs[1]['selected_runtime_snapshot'],Win32_lifecycle_qualification_SHA256=io.sha('data/metadata/E1010_tree_cleanup_qualification_v2.json'),local_input_hash_bindings={},before_actual_selection_name_or_member_decode=True,original_failed_lifecycle_edition_preserved=True,actual_guard='tools/run_with_storage_base_guard_v6_tree.py',source_scope='EXACT16_BYTE_FORMAT_AND_ONE_FULL_BOUNDED_DOCUMENT_ONLY',not_full_environment_or_loaded_image_trace=True));print('E1010 exact member/format/two-reading release frozen before actual source.')
