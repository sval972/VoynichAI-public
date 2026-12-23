from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,ssl,urllib.request
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E919_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['network_requests']==0
assert len(q['capture_cases'])==14 and len(q['full_pipeline_cases'])==3 and len(q['claim_cases'])==11 and len(q['fresh_final_entries'])==7 and len(q['process_controls'])==3
tags=['OP_E919_methods_history_v1','OP_E919_registration_v1','OP_E919_request_build_v1','OP_E919_qualification_runtime_repair_v1','OP_E919_qualification_v2']
for tag in tags:io.guard(tag)
g=io.read('logs/storage_resume_2026_10_03/OP_E919_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['storage_events']and not g['stop_reason']
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/work').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E919.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
profile=io.owned([io.BUNDLED,'-B','-X','utf8','tools/E919_runtime_profile.py'],io.BASE+'/runtime_profile',20)
io.write(io.BASE+'/runtime_profile_terminal.json',profile);assert profile['returncode']==0 and profile['child_ended']and not profile['timeout']
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/E841_render_process.py',
 'tools/E911_io.py','tools/E911_contract.py','tools/E911_reference.py','tools/E911_pairs.py','tools/E911_pair_reference.py','tools/E908_contract.py','tools/E908_reference.py',
 'tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
 'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E918_controller.py','tools/E918_io.py'}
for folder,pattern in [('tools','*E919*'),('data/metadata','E919*'),('results/E919','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E919_qualification_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,ssl,urllib.request]}
runtime_files={x['path']:x['sha256']for x in io.read('data/metadata/E919_selected_bundle_runtime.json')['runtime_files']}
runtime_files.update({p:hashlib.sha256(Path(p).read_bytes()).hexdigest()for p in runtime})
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E919_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=h)for p,h in sorted(runtime_files.items())],
 before_request_or_views=True,owned_capture_PDF_render_PNG_claim_full_final_paths_qualified=True,
 failed_pre_fixture_runtime_import_preserved=True,selected_runtime_fingerprints_not_full_environment=True))
print('E919 qualified exact request/four-page protocol/code/runtime frozen before source.')
