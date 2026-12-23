from pathlib import Path
import sys,ast,subprocess,json,hashlib,re,datetime,urllib.request,ssl,email.message,codecs
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E962_io as io
from tools.E962_claim_entry import actual_paths
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');assert q['status']==o['status']=='PASS'and len(q['header_cases'])>=30 and len(q['source_cases'])==17 and len(q['scan_cases'])==12 and len(q['fresh_full_flows'])==5 and len(q['injected_real_owned_actor_partial_controls'])==12 and q['quote_25_allowed_26_refused']and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_key_refused']and len(o['cases'])==24 and o['all_owned_children_ended']
tags=['OP_E962_'+s+'_v1'for s in ['registration','code_preparation','stage_preparation','qualification','outer_qualification']]
tags=[t.replace('qualification_v1','qualification_v2').replace('stage_preparation_v1','stage_preparation_v3')for t in tags]
for tag in tags:io.guard(tag)
assert not io.local('logs/storage_resume_2026_10_03/OP_E962_build_v1_guard.json').exists()
for p in ['raw','window','reading','claims','human_claim_ledger.json','independent_audit.json','tool_intent.json','claim_runtime_config.json']:assert not io.local(io.BASE+'/'+p).exists()
assert not io.local('data/metadata/E962_human_decisions.json').exists()
io.write(io.BASE+'/request_config.json',dict(version='E962_REQUEST_CONFIG_V1',out=io.BASE+'/raw',fixture_case_path=None));io.write(io.BASE+'/window_config.json',dict(source_path=io.BASE+'/raw/packet.json'));io.write(io.BASE+'/claim_entry_config.json',actual_paths())
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E962.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E918_io.py','tools/project_stream_hash_OP.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E962*'),('data/metadata','E962*'),('results/E962','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
assert sum(io.local(p).stat().st_size for p in paths)<24*2**20
runtime={sys.executable,json.__file__,hashlib.__file__,re.__file__,datetime.__file__,urllib.request.__file__,ssl.__file__,email.message.__file__,codecs.__file__}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E962_freeze_v2',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_source_access=True,actual_BUILD_reserved_after_release_and_intent=True,owned_stubs_not_real_network_qualification=True,three_configs_created_once=True,selected_runtime_fingerprints_not_full_TLS_OS_backend=True));print('E962 source-free release frozen; no request.')
