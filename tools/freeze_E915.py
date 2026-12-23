from pathlib import Path
import sys,ast,subprocess,json,hashlib,urllib.request,http.client,ssl,html.parser
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E915_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['source_free']and q['no_actual_HTML_request_or_parse']
assert len(q['cases'])>=35 and len(q['capture_cases'])==10 and len(q['fresh_entries'])==6 and len(q['owned_controls'])==3
tags=['OP_E915_selected_page_preparation_v1','OP_E915_registration_v1','OP_E915_build_v1','OP_E915_qualification_v2','OP_E915_literal_query_repair_v1','OP_E915_freezer_build_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.RAW).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E915.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py',
 'tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pat in [('tools','*E915*'),('data/metadata','E915*'),('results/E915','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pat)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
paths.update('logs/storage_resume_2026_10_03/OP_E915_qualification_v1'+x for x in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
runtime_paths={sys.executable};no_file=[]
for module in [json,urllib.request,http.client,ssl,ssl._ssl,html.parser]:
 p=getattr(module,'__file__',None)
 if type(p)is str and Path(p).is_file():runtime_paths.add(p)
 else:no_file.append(module.__name__)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E915_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime_paths)],
 no_file_or_builtin_modules=no_file,selected_fingerprints_not_full_OS_or_trust_inventory=True,
 before_real_GET_HTML_parse=True,shared_HTMLParser_engine_limitation_preserved=True,reviewed_network_execution_required=True))
print('E915 qualified exact-route code/inputs/selected runtime frozen before sole reviewed GET.')
