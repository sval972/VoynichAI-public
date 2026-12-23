from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,re,html,html.parser,urllib.parse,ipaddress
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E922_io as io
from tools.E922_producer import LABEL
r=io.read(io.REG);assert r['exact_label']==LABEL
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for role,source in r['sources'].items():assert io.sha(source['path'])==source['SHA256']and io.local(source['path']).stat().st_size==source['bytes']
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['network_requests']==0
assert len(q['cases'])>=40 and len(q['fresh_full_driver_entries'])==8 and len(q['real_injected_partial_actor_controls'])==3 and q['standalone_success']and q['full_final_write_strict_reread_and_unsafe_href_projection_qualified']
tags=['OP_E922_named_tool_preparation_v1','OP_E922_registration_v1','OP_E922_build_v1','OP_E922_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E922.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py',
 'tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py',
 'tools/E918_controller.py','tools/E918_io.py'}
for folder,pattern in [('tools','*E922*'),('data/metadata','E922*'),('results/E922','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re,html,html.parser,urllib.parse,ipaddress]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E922_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],
 before_actual_named_href_selection=True,full_driver_final_and_source_contracts_qualified=True,no_rawHTML_reparse_or_network=True,
 selected_runtime_fingerprints_not_full_environment=True,same_source_witnesses_not_independent_documents=True))
print('E922inputwitnesses/exactnamedcriteria/qualifiedcode/runtime frozen before actual local selection.')
