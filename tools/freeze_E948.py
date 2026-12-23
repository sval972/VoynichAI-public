from pathlib import Path
import sys,ast,subprocess,json,hashlib,collections
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E948_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/outer_qualification.json')
assert q['status']==z['status']=='PASS'and q['no_actual_3x3_exhaustive_run']and z['no_actual_3x3_exhaustive_run']
assert len(q['hand_extrema_cases'])==10 and len(q['small_exhaustive_grids'])==4 and len(q['invalid_cases'])>=20 and len(q['auditor_corruption_refusals'])>=15 and len(q['fresh_full_final_entries'])==4 and len(q['real_actor_partial_controls'])==6 and q['standalone_success']and len(z['cases'])==4
tags=['OP_E948_registration_v1','OP_E948_build_v1','OP_E948_qualification_v1','OP_E948_outer_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E948.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E896_common.py','tools/E843_io.py'}
for folder,pattern in [('tools','*E948*'),('data/metadata','E948*'),('results/E948','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}
for m in [json,hashlib,collections]:
 path=getattr(m,'__file__',None)
 if type(path)is str and Path(path).is_file():runtime.add(path)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E948_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],selected_runtime_fingerprints_not_full_environment=True,before_actual_component_interval_enumeration=True,complete_final_and_certificates_qualified=True,source_free=True))
print('E948 exact source-free spec/certificates/qualified complete workflow frozen before main universe.')
