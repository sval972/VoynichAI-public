from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1008_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);qs=[io.read(io.BASE+'/'+x+'_qualification.json')for x in ['pairing','frames','process','gates_report']];assert all(x['status']=='PASS'for x in qs)and len(qs[2]['cases'])==30
for v in [r,*qs]:
 for p,h in v['bindings'].items():assert io.sha(p)==h,p
old=io.read('data/metadata/E1007_code_freeze.json');context=io.read('data/metadata/E1008_framework_preparation.json')
for p,h in context['old_frozen_component_bindings'].items():assert io.sha(p)==h==old['bindings'][p]
tags=['OP_E1008_registration_v1','OP_E1008_framework_preparation_v1','OP_E1008_pairing_qualification_v1','OP_E1008_frames_qualification_v1','OP_E1008_process_qualification_v1','OP_E1008_gates_report_qualification_v1']
for tag in tags:io.guard(tag)
for p in ['actual_config.json','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
a=io.read('results/E1007/v1/independent_audit.json');assert a['prediction_pass']is True
counts=[s['directory']['directory_member_count']for s in a['projection']['archive_slots']];assert counts==[20275,20282]
io.write(io.BASE+'/actual_config.json',dict(inputs=io.read(io.SPEC)['inputs'],expected_counts=counts))
paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E991_ledger_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E896_common.py'}
for folder,pattern in [('tools','*E1008*'),('data/metadata','E1008*'),('experiments','E1008*'),('results/E1008','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+32*2**20<128*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1008_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=snapshot(),runtime_files=old['runtime_files'],before_actual_cached_directory_decoding=True,no_member_or_role_or_native_admission=True,actual_expected_counts_from_frozen_E1007_aggregate=counts));print('E1008 cached source/interpretation/process release frozen before actual names.')
