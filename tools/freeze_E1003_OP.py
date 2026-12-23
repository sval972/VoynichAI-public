from pathlib import Path
import sys,hashlib,urllib.request,http.client,ssl,email.message
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1003_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);t=io.read(io.BASE+'/transport_qualification_v3.json');m=io.read(io.BASE+'/metadata_qualification.json');p=io.read(io.BASE+'/process_qualification.json');g=io.read(io.BASE+'/gates_qualification.json');q=io.read(io.BASE+'/report_qualification.json');assert all(v['status']=='PASS'for v in [t,m,p,g,q])and len(t['cases'])==17 and len(p['cases'])==16 and len(g['probes'])==2
for v in [r,t,m,p,g,q]:
 for path,h in v['bindings'].items():
  if v is t and path=='tools/E1003_io.py':assert h==g['old_qualified_IO_SHA256']==io.sha(g['recovered_path'])and g['existing_qualified_IO_module_only_extended_by_new_function']and g['current_IO_SHA256']==io.sha(path)
  else:assert io.sha(path)==h,path
assert not io.local(io.BASE+'/transport_qualification_v2.json').exists();bad=io.read('logs/storage_resume_2026_10_03/OP_E1003_transport_qualification_v2_guard.json');assert bad['worker_returncode']==1 and not bad['stop_reason']and not bad['storage_events']
note=io.read('data/metadata/E1003_fixture_note_count_correction.json');assert note['actual_preserved_v2_owned_fixture_folders']==14
tags=['OP_E1003_registration_v1','OP_E1003_transport_qualification_v1','OP_E1003_header_v2_preparation_v1','OP_E1003_transport_fixture_v3_preparation_v1','OP_E1003_transport_qualification_v3','OP_E1003_metadata_spacing_v2_preparation_v1','OP_E1003_metadata_qualification_v1','OP_E1003_process_qualification_v1','OP_E1003_gates_qualification_v1','OP_E1003_report_qualification_v1']
for tag in tags:io.guard(tag)
for name in ['actual_config.json','tool_intent.json','raw','source_run','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+name).exists()
io.write(io.BASE+'/actual_config.json',dict(packets=[io.BASE+'/raw/'+str(i)+'/packet.json'for i in range(2)]))
paths=set(r['bindings'])|set(io.read('data/metadata/E1002_code_freeze.json')['active_executable_code_paths'])|{io.REG,'tools/E999_runtime.py','tools/E999_release_batch.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E1003*'),('data/metadata','E1003*'),('experiments','E1003*'),('results/E1003','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E1003_transport_qualification_v2']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<64*2**20;rt=snapshot();runtime={v['path']:v for v in rt['selected_files']}
for module in [urllib.request,http.client,ssl,email.message]:
 path=str(Path(module.__file__).resolve());runtime[path]=dict(path=path,sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1003_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=rt,runtime_files=list(runtime.values()),not_full_environment_TLS_trust_or_wire_attestation=True,before_two_exact_metadata_GETs=True,no_dataset_README_code_or_native_admission=True));print('E1003 two exact metadata GETs/independent readers frozen before source.')
