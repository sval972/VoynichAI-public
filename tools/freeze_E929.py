from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E929_io as io
from tools.E929_claims import TITLE
r=io.read(io.REG);assert r['identity_literal']==TITLE and r['window_scalars']==16000
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['network_requests']==0
assert len(q['window_cases'])==19 and len(q['claim_cases'])>=24 and len(q['fresh_window_driver_entries'])==4 and len(q['fresh_complete_final_entries'])==7 and len(q['fresh_date_role_final_entries'])==2 and len(q['date_role_cases'])>=5 and len(q['real_partial_controls'])==6 and q['standalone_success']and len(q['strict_JSON_refusals'])==4 and q['full_final_write_strict_reread']
tags=['OP_E929_record_preparation_v1','OP_E929_registration_v1','OP_E929_build_v1','OP_E929_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/raw').exists()and not io.local(io.BASE+'/tool_intent.json').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E929.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E929*'),('data/metadata','E929*'),('results/E929','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E929_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_managed_open=True,full_window_and_final_output_qualified=True,exact_capture_code='data/metadata/E929_capture_code.js.txt',selected_runtime_fingerprints_not_full_environment=True,remote_backend_not_fingerprinted=True,original_benchmark_DOI_route_not_authenticated_edition=True))
print('E929 exact open/16kwindow/scopedclaims/full final qualified code/runtime frozen before access.')
