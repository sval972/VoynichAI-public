from pathlib import Path
import sys,ast,subprocess,json,hashlib,gzip,fractions,zlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E959_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/outer_qualification.json');assert q['status']==z['status']=='PASS'and q['no_main_grid_before_freeze']and z['no_main_grid']and len(q['hand_cases'])==6 and q['small_grid_questions']==344 and q['small_grid_reference_mask_visits']==1256 and len(q['transformation_controls'])==6 and len(q['invalid_refusals'])>=26 and len(q['corrupted_certificate_refusals'])>=16 and len(q['fresh_full_final_flows'])==4 and len(q['real_actor_partial_controls'])==6 and len(q['strict_JSON_refusals'])==4 and q['standalone_success']and q['duplicate_final_key_refused']and len(z['fresh_full_outer_flows'])==4 and len(z['failure_refusal_controls'])==5
tags=['OP_E959_registration_v1','OP_E959_stage_preparation_v1','OP_E959_build_v1','OP_E959_qualification_v1','OP_E959_outer_qualification_v1']
for t in tags:io.guard(t)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
io.write(io.BASE+'/final_config.json',dict(version='E959_IMMUTABLE_OUTER_V1',source=r['main_spec_path'],out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E959.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E959*'),('data/metadata','E959*'),('results/E959','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json']);folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable}
for m in [json,hashlib,gzip,fractions,zlib]:
 p=getattr(m,'__file__',None)
 if type(p)is str and Path(p).is_file():runtime.add(p)
assert sum(io.local(p).stat().st_size for p in paths)<24*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E959_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_main_grid=True,source_free=True,selected_runtime_fingerprints_not_full_environment=True,qualified_full_final_and_exact_outer=True));print('E959 exact main spec, math kernels, certificates and qualified workflow frozen before main grid.')
