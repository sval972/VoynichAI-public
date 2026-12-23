from pathlib import Path
import sys,subprocess,ast,json,hashlib,re,datetime,urllib.request,ssl,http.client,csv,base64,_csv,binascii
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E981_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification_v3.json');o=io.read(io.BASE+'/outer_qualification.json');assert q['status']==o['status']=='PASS'and len(q['cases'])>=35 and len(q['malformed_packet_cases'])==9 and len(q['full_fresh_flows'])==4 and len(q['both_position_real_partial_controls'])==6 and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_refused']and q['standalone_success']and q['owned_GET_source_contract_qualified']and len(o['cases'])==17 and o['all_owned_children_ended']
from tools.E981_runtime import snapshot
assert q['runtime_qualification']['status']=='PASS';identity=snapshot();assert identity==q['runtime_qualification']['actual_selected_runtime_snapshot'];assert Path(io.WORKER).resolve()==Path(identity['interpreter_executable']).resolve()
tag_versions={'registration':1,'code_preparation':2,'stage_preparation':3,'qualification':3,'outer_qualification':1}
tags=['OP_E981_'+key+'_v'+str(version)for key,version in tag_versions.items()]
for t in tags:io.guard(t)
assert not io.local('logs/storage_resume_2026_10_03/OP_E981_build_v1_guard.json').exists()
for p in ['raw','run','independent_audit.json','tool_intent.json','reading']:assert not io.local(io.BASE+'/'+p).exists()
io.write(io.BASE+'/request_config.json',dict(version='E981_REQUEST_CONFIG_V1',out=io.BASE+'/raw',fixture_case_path=None));io.write(io.BASE+'/final_config.json',dict(version='E981_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E981.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths={'logs/storage_resume_2026_10_03/OP_E981_qualification_v2.log','logs/storage_resume_2026_10_03/OP_E981_qualification_v2_guard.json','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v2.log','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v2_guard.json','logs/storage_resume_2026_10_03/OP_E981_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E981_qualification_v1_guard.json','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E981_stage_preparation_v1_guard.json'}|set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E981*'),('data/metadata','E981*'),('results/E981','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);fd=io.local('logs/stage_dispatch/'+tag)
 if fd.is_dir():paths.update(p.relative_to(R).as_posix()for p in fd.iterdir()if p.is_file())
payload=b''.join(p.encode()+b'\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout;assert 'data/raw/catalogue/E896/entity.bin'not in paths
a=io.read('data/metadata/E967_process_partial.json');assert a['actual_HEAD_calls_started']==0 and all(not io.local(p).exists()for p in a['original_missing_paths'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode())
assert sum(io.local(p).stat().st_size for p in paths)<12*2**20;io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E981_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=identity['selected_files'],runtime_identity_snapshot=identity,before_actual_catalogue_GET=True,actual_BUILD_reserved_after_release_permit_intent=True,stub_qualification_not_real_transport=True,selected_runtime_fingerprints_not_full_environment=True));print('E981 GET pinned-blob client/config/qualified metadata release frozen before source call.')
