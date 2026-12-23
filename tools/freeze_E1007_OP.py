from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1007_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);qs=[io.read(io.BASE+'/'+x+'_qualification.json')for x in ['directory','source','process','gates_report']];assert all(x['status']=='PASS'for x in qs)and len(qs[2]['cases'])==28
for v in [r,*qs]:
 for p,h in v['bindings'].items():assert io.sha(p)==h,p
old=io.read('data/metadata/E1006_code_freeze.json');c=io.read('data/metadata/E1007_framework_preparation.json')
for p,h in c['old_frozen_component_bindings'].items():assert io.sha(p)==h==r['bindings'].get(p,old['bindings'].get(p))
for p,h in io.read('data/metadata/E1007_framework_v2_preparation_note.json')['partial_emitted_bindings'].items():assert io.sha(p)==h,p
tags=['OP_E1007_registration_v1','OP_E1007_framework_v2_preparation','OP_E1007_framework_completion_v2','OP_E1007_directory_qualifier_v2_preparation','OP_E1007_directory_qualification_v2','OP_E1007_source_qualification_v1','OP_E1007_process_qualification_v1','OP_E1007_gates_report_qualification_v1']
for tag in tags:io.guard(tag)
for p in ['actual_config.json','tool_intent.json','raw','source_run','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
io.write(io.BASE+'/actual_config.json',dict(packets=[io.BASE+'/raw/'+str(i)+'/packet.json'for i in range(2)]))
paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E1007*'),('data/metadata','E1007*'),('experiments','E1007*'),('results/E1007','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E1007_framework_preparation_v1','OP_E1007_directory_qualification_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+64*2**20<256*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1007_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=snapshot(),runtime_files=old['runtime_files'],before_two_pinned_background_GETs=True,no_member_payload_or_native_admission=True,original_failed_preparations_and_fixtures_preserved=True));print('E1007 complete source/directory release frozen before external acquisition.')
