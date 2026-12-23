from pathlib import Path
import sys,subprocess,hashlib,json,re,datetime,ast,string
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E975_io as io
import urllib.request,urllib.error,urllib.response,email.message
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json');assert q['status']==o['status']=='PASS'and len(q['cases'])>=20 and len(q['fresh_full_outer_flows'])==4 and len(q['real_both_position_partial_controls'])==6 and len(q['strict_JSON_refusals'])==4 and q['duplicate_final_refused']and q['standalone_success']and len(o['fresh_full_outer_entries'])==4 and len(o['failed_or_missing_or_deadline_controls'])==5 and o['all_owned_children_ended']
tags=['OP_E975_'+s+'_v1'for s in ['registration','code_preparation','stage_preparation','build','qualification','outer_qualification']]
tags[0]='OP_E975_registration_v1'
for t in tags:io.guard(t)
for p in ['run','independent_audit.json','raw','launch_permit.json']:assert not io.local(io.BASE+'/'+p).exists()
io.write(io.BASE+'/final_config.json',dict(version='E975_IMMUTABLE_OUTER_V1',source=io.SOURCE,out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E975.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E975*'),('data/metadata','E975*'),('results/E975','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);fd=io.local('logs/stage_dispatch/'+tag)
 if fd.is_dir():paths.update(p.relative_to(R).as_posix()for p in fd.iterdir()if p.is_file())
payload=b''.join(p.encode()+b'\0'for p in sorted(paths));ignored=subprocess.run(['git','check-ignore','--no-index','-z','--stdin'],cwd=R,input=payload,capture_output=True);assert ignored.returncode in [0,1]and not ignored.stdout
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode())
assert sum(io.local(p).stat().st_size for p in paths)<12*2**20;runtime={sys.executable,json.__file__,hashlib.__file__,re.__file__,datetime.__file__,string.__file__}|{urllib.request.__file__,urllib.error.__file__,urllib.response.__file__,email.message.__file__};io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E975_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_evaluation=True,sourcefree_artificial_problem=True,no_new_source_or_pixel_request=True,selected_runtime_fingerprints_not_full_OS=True));print('E975 local metadata predicate/immutable config frozen before actual evaluation.')
