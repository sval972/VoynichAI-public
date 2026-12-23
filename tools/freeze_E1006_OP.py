from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1006_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);qs=[io.read(io.BASE+'/'+x+'_qualification.json')for x in ['metadata','process','gates','report']];assert all(x['status']=='PASS'for x in qs)and len(qs[1]['cases'])==20
for v in [r,*qs]:
 for p,h in v['bindings'].items():assert io.sha(p)==h,p
old=io.read('data/metadata/E1004_code_freeze.json');c=io.read('data/metadata/E1006_framework_preparation.json')
for p,h in c['old_frozen_component_bindings'].items():assert io.sha(p)==h==old['bindings'][p]
tags=['OP_E1006_registration_v1','OP_E1006_framework_preparation_v1','OP_E1006_qualification_v2_preparation','OP_E1006_qualification_v3_preparation','OP_E1006_metadata_qualification_v3','OP_E1006_process_qualification_v1','OP_E1006_gates_qualification_v1','OP_E1006_report_qualification_v1']
for tag in tags:io.guard(tag)
for p in ['actual_config.json','tool_intent.json','raw','source_run','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
io.write(io.BASE+'/actual_config.json',dict(packets=[io.BASE+'/raw/0/packet.json']))
paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E1006*'),('data/metadata','E1006*'),('experiments','E1006*'),('results/E1006','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E1006_metadata_qualification_v1','OP_E1006_metadata_qualification_v2']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<64*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1006_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=snapshot(),runtime_files=old['runtime_files'],before_single_pinned_license_GET=True,fixture_failure_versions_preserved=True,no_archive_or_native_admission=True));print('E1006 release frozen before source.')
