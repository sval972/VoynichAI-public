from pathlib import Path
import sys,ast,subprocess,json,hashlib,base64,struct,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E935_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['all_owned_children_ended']and q['no_actual_retained_payload_decode']and len(q['real_actor_partial_controls'])==6 and len(q['strict_raw_refusals'])==4
tags=['OP_E935_registration_v1','OP_E935_qualification_v1']
for t in tags:io.guard(t)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E935.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E934_control_worker.py','tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E935*'),('data/metadata','E935*'),('results/E935','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for t in tags:paths.update('logs/storage_resume_2026_10_03/'+t+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable};no_file=[]
for m in [json,hashlib,base64,struct,zlib]:
 p=getattr(m,'__file__',None)
 if type(p)is str and Path(p).is_file():runtime.add(p)
 else:no_file.append(m.__name__)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E935_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],no_file_modules=no_file,selected_runtime_fingerprints_not_full_environment=True,before_actual_retained_owned_payload_decode=True,no_native_view_permission=True))
print('E935 qualified offlineimplementation/input hashes frozen before actual retained-payload decode.')
