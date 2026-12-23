from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1004_io as io
from tools.E999_runtime import snapshot
from tools.E989_release_classification import classify
r=io.read(io.REG);m=io.read(io.BASE+'/metadata_qualification.json');p=io.read(io.BASE+'/process_qualification.json');g=io.read(io.BASE+'/gates_qualification.json');q=io.read(io.BASE+'/report_qualification.json');assert all(v['status']=='PASS'for v in [m,p,g,q])and len(p['cases'])==16 and len(g['probes'])==2
for v in [r,m,p,g,q]:
 for path,h in v['bindings'].items():assert io.sha(path)==h,path
old=io.read('data/metadata/E1003_code_freeze.json');context=io.read('data/metadata/E1004_framework_preparation.json')
for path,h in context['old_frozen_component_bindings'].items():assert io.sha(path)==h==old['bindings'][path]
def node(text,name):return next(n for n in ast.parse(text).body if getattr(n,'name',None)==name)
for name in ['NoRedirect','acquire_one']:
 a=io.local('tools/E1003_request.py').read_text();b=io.local('tools/E1004_request.py').read_text().replace('E1004','E1003');assert ast.dump(node(a,name))==ast.dump(node(b,name))
for role in ['A','B']:
 a=io.local('tools/E1003_metadata_'+role+'.py').read_text();b=io.local('tools/E1004_packet_'+role+'.py').read_text().replace('E1004','E1003');assert ast.dump(node(a,'packet'))==ast.dump(node(b,'packet'))
tags=['OP_E1004_registration_v1','OP_E1004_framework_preparation_v1','OP_E1004_metadata_qualification_v1','OP_E1004_process_qualification_v1','OP_E1004_gates_qualification_v1','OP_E1004_report_qualification_v1']
for tag in tags:io.guard(tag)
for name in ['actual_config.json','tool_intent.json','raw','source_run','run','independent_audit.json','launch_permit.json','reading']:assert not io.local(io.BASE+'/'+name).exists()
io.write(io.BASE+'/actual_config.json',dict(packets=[io.BASE+'/raw/0/packet.json']))
paths=set(r['bindings'])|set(old['active_executable_code_paths'])|{io.REG,'tools/check_preserved_headers_staged_OP_v1.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E1004*'),('data/metadata','E1004*'),('experiments','E1004*'),('results/E1004','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
assert sum(io.local(p).stat().st_size for p in paths)+16*2**20<64*2**20;rt=snapshot();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1004_freeze_v1',**classify(paths,R),local_input_hash_bindings={},selected_runtime_snapshot=rt,runtime_files=old['runtime_files'],before_single_pinned_commit_GET=True,namespace_only_request_and_packet_AST_proof=True,not_full_environment_or_wire_attestation=True,no_tree_file_native_or_H012_admission=True));print('E1004 singleton pinned commit/tree-reference release frozen before source.')
