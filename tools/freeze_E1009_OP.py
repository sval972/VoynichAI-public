from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1009_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);qs=[io.read(io.BASE+'/'+x+'_qualification.json')for x in ['selection','frames','process','gates_report','selection_receipt']];assert all(x['status']=='PASS'for x in qs)and len(qs[2]['cases'])==30
for v in [r,*qs]:
 for p,h in v['bindings'].items():assert io.sha(p)==h,p
old=io.read('data/metadata/E1008_code_freeze.json');context=io.read('data/metadata/E1009_framework_preparation.json')
for p,h in context['old_frozen_component_bindings'].items():assert io.sha(p)==h==old['bindings'][p]
tags=['OP_E1009_registration_v1','OP_E1009_framework_preparation_v1','OP_E1009_selection_qualifier_v2_preparation','OP_E1009_selection_receipt_qualification_v1','OP_E1009_release_code_preparation_v1','OP_E1009_selection_qualification_v2','OP_E1009_frames_qualification_v1','OP_E1009_process_qualification_v1','OP_E1009_gates_report_qualification_v1']
for tag in tags:io.guard(tag)
for p in ['actual_config.json','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
a=io.read('results/E1008/v1/independent_audit.json');assert a['prediction_pass']is True
profile=dict(record_counts=io.read(io.SPEC)['expected_record_counts'],source_counts=io.read(io.SPEC)['expected_source_counts']);assert profile['record_counts']==a['projection']['output_row_counts']and profile['source_counts']==a['projection']['input_rows_by_slot']
io.write(io.BASE+'/actual_config.json',dict(inputs=io.read(io.SPEC)['inputs'],profile=profile))
paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'logs/project_state_archives/PROJECT_STATE_pre_E1009_active_implementation_20261022.md','tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E991_ledger_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E896_common.py'}
for folder,pattern in [('tools','*E1009*'),('data/metadata','E1009*'),('experiments','E1009*'),('results/E1009','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E1009_selection_qualification_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+8*2**20<32*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1009_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=snapshot(),runtime_files=old['runtime_files'],before_actual_cached_directory_decoding=True,payload_closed_and_no_native_role_admission=True,actual_profile_from_frozen_E1008_aggregate=profile));print('E1009 cached source/interpretation/process release frozen before actual names.')
