from pathlib import Path
import sys,ast,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1005_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);items=[io.read(io.BASE+'/'+name+'.json')for name in ['git_object_qualification','metadata_qualification','process_qualification','gates_qualification','report_qualification']];assert all(v['status']=='PASS'for v in items)
for v in [r]+items:
 for path,h in v['bindings'].items():assert io.sha(path)==h,path
process=items[2];required={'positive','negative','unavailable','contract','complete empty source','both ledger caps'}|{role+'_'+fault for role in ['A','B']for fault in ['failure','missing','deadline','disagreement','metadata_missing','metadata_mutation','ledger_missing','ledger_mutation','root_mutation','ledger_cap']};assert set(process['cases'])==required
old=io.read('data/metadata/E1004_code_freeze.json');context=io.read('data/metadata/E1005_framework_preparation.json')
for path,h in context['old_component_bindings'].items():assert io.sha(path)==h
def node(text,name):return next(n for n in ast.parse(text).body if getattr(n,'name',None)==name)
for name in ['NoRedirect','acquire_one']:
 a=io.local('tools/E1004_request.py').read_text();b=io.local('tools/E1005_request.py').read_text().replace('E1005','E1004');assert ast.dump(node(a,name))==ast.dump(node(b,name))
for role in ['A','B']:
 a=io.local('tools/E1004_packet_'+role+'.py').read_text();b=io.local('tools/E1005_packet_'+role+'.py').read_text().replace('E1005','E1004');assert ast.dump(node(a,'packet'))==ast.dump(node(b,'packet'))
 a=node(io.local('tools/E977_tree_'+role+'.py').read_text(),'normalize');b=node(io.local('tools/E1005_tree_frame_'+role+'.py').read_text(),'normalize');assert [ast.dump(n)for n in a.body[:-1]]==[ast.dump(n)for n in b.body[:-1]]
tags=['OP_E1005_registration_v1','OP_E1005_framework_preparation_v1','OP_E1005_git_object_qualification_v1','OP_E1005_ledger_adapter_preparation_v1','OP_E1005_default_fixture_preparation_v1','OP_E1005_metadata_qualification_v1','OP_E1005_process_qualification_v1','OP_E1005_gates_qualification_v1','OP_E1005_report_qualification_v1']
for tag in tags:io.guard(tag)
for name in ['actual_config.json','tool_intent.json','raw','source_run','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+name).exists()
io.write(io.BASE+'/actual_config.json',dict(packets=[io.BASE+'/raw/0/packet.json']))
paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E1005*'),('data/metadata','E1005*'),('experiments','E1005*'),('results/E1005','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
oracle=items[0];cache=sum(p.stat().st_size for p in io.local(oracle['oracle_repo']).rglob('*')if p.is_file())+io.local(oracle['oracle_empty_config']).stat().st_size;assert sum(io.local(p).stat().st_size for p in paths)+cache+16*2**20<64*2**20;runtime={v['path']:v for v in old['runtime_files']};runtime[oracle['Git_executable']]=dict(path=oracle['Git_executable'],sha256=oracle['Git_executable_SHA256']);assert hashlib.sha256(Path(oracle['Git_executable']).read_bytes()).hexdigest()==oracle['Git_executable_SHA256']
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1005_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=snapshot(),runtime_files=list(runtime.values()),owned_Git_oracle_cache_bytes=cache,oracle_cache_local_only_not_required_by_actual_reader=True,actual_scientific_entries=['tools/E1005_tree_driver.py','tools/E1005_tree_worker.py'],before_single_pinned_tree_GET=True,no_blob_archive_image_stroke_native_or_H012_admission=True));print('E1005 full-node/full-certificate tree-object audit frozen before source; oracle cache local and counted.')
