from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1001_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);m=io.read(io.BASE+'/math_qualification_v2.json');p=io.read(io.BASE+'/process_qualification.json');q=io.read(io.BASE+'/report_qualification.json');assert m['status']==p['status']==q['status']=='PASS'and m['random_and_explicit_models']==245 and len(m['explicit_censors'])==10 and len(p['cases'])==15
for v in [r,m,p,q]:
 for path,h in v['bindings'].items():assert io.sha(path)==h,path
for path,h in r['local_input_hash_bindings'].items():assert io.sha(path)==h,path
tags=['OP_E1001_registration_v1','OP_E1001_math_fixture_v2_preparation_v1','OP_E1001_math_qualification_v2','OP_E1001_process_qualification_v1','OP_E1001_report_qualification_v1']
for tag in tags:io.guard(tag)
g=io.read('logs/storage_resume_2026_10_03/OP_E1001_math_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events']and not g['stop_reason'];assert not io.local(io.BASE+'/math_qualification.json').exists()
note=io.read('data/metadata/E1001_math_fixture_v2_preparation.json')
for path,h in note['core_algorithms_unchanged'].items():assert io.sha(path)==h,path
for name in ['actual_config.json','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+name).exists()
io.write(io.BASE+'/actual_config.json',dict(source_spec=r['source_spec_path'],length=r['length'],caps=r['caps'],counting_seconds=r['counting_seconds']))
paths=set(r['bindings'])|set(r['local_input_hash_bindings'])|set(io.read('data/metadata/E998_code_freeze.json')['active_executable_code_paths'])|{io.REG,'tools/E999_runtime.py','tools/E999_release_batch.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E1001*'),('data/metadata','E1001*'),('results/E1001','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E1001_math_qualification_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<64*2**20;rt=snapshot();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1001_freeze_v1',**classify(paths,R),local_input_hash_bindings=r['local_input_hash_bindings'],selected_runtime_snapshot=rt,runtime_files=rt['selected_files'],before_actual_fixed_length_count=True,no_native_or_new_key_or_message_example=True))
print('E1001 fixed41distinct-string counts frozen before actual control input.')
