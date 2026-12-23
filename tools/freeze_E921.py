from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,re,ssl,html.parser,urllib.request,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E921_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');b=io.read(io.BASE+'/boundary_qualification.json')
assert q['status']==b['status']=='PASS'and q['owned_only']and q['network_requests']==b['network_requests']==0
assert len(q['HTML_cases'])>=30 and len(q['capture_cases'])==10 and len(q['fresh_extraction_and_independent_audit_entries'])==3 and len(q['claim_cases'])==12 and len(q['fresh_full_final_entries'])==8 and len(q['process_controls'])==3
assert len(b['word_cases'])==2 and len(b['injected_real_process_partial_controls'])==3
tags=['OP_E921_selected_page_preparation_v1','OP_E921_registration_v1','OP_E921_build_v1','OP_E921_qualification_v1','OP_E921_boundary_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/extraction').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E921.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py',
 'tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py',
 'tools/E918_controller.py','tools/E918_io.py'}
for folder,pattern in [('tools','*E921*'),('data/metadata','E921*'),('results/E921','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re,ssl,html.parser,urllib.request,urllib.parse]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E921_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],
 before_request_or_reading=True,capture_collectors_claims_scopes_full_final_and_partial_controls_qualified=True,
 shared_HTMLParser_not_independent_documentary_witness=True,selected_runtime_fingerprints_not_full_OS_TLS_trust_or_environment=True))
print('E921 qualified exact request/window/GT-and-role criteria/code/runtime frozen before source.')
