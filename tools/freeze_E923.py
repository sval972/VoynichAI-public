from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,re,html,html.parser,urllib.parse,urllib.request,urllib.error,email.message,ipaddress,http.client,socket
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E923_io as io
r=io.read(io.REG);assert r['URL']==io.URL
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['network_requests']==0
assert len(q['header_cases'])>=40 and len(q['capture_cases'])==7 and len(q['collection_cases'])==10 and len(q['claim_cases'])==9 and len(q['fresh_full_driver_final_entries'])==6 and len(q['real_injected_partial_actor_controls'])==3 and q['standalone_success']and len(q['strict_JSON_refusals'])==4 and q['HEAD_never_read_and_ineligible_GET_never_started_or_read']and q['full_final_serialization_strict_reread']
tags=['OP_E923_metadata_preparation_v1','OP_E923_registration_v1','OP_E923_versions_v1','OP_E923_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E923.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E923*'),('data/metadata','E923*'),('results/E923','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re,html,html.parser,urllib.parse,urllib.request,urllib.error,email.message,ipaddress,http.client,socket]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E923_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_HEAD_or_GET=True,conditional_body_and_full_final_path_qualified=True,selected_runtime_fingerprints_not_full_environment=True,HTTP_not_authenticated=True))
print('E923 qualified metadata/body gates, criteria, code and selected runtime frozen before requests.')
