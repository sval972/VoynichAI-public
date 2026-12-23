from pathlib import Path
import sys,ast,subprocess,json,hashlib,math
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E912_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');p=io.read(io.BASE+'/process_qualification.json')
assert q['status']=='PASS'and q['source_free']and q['masks']==512 and q['conditions']==4 and not q['full4x4_enumeration_done']
assert len(q['auditor_corruption_refusals'])>=18 and len(q['owned_controls'])==3 and q['actual_fresh_worker_entry_roles']==['A','B']
assert p['status']=='PASS'and len(p['cases'])==5 and p['no_actual4x4']
tags=['OP_E912_registration_v1','OP_E912_qualification_v1','OP_E912_process_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for path in [io.REG,r['protocol_path'],'tools/register_E912.py']:
 assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==(R/path).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/run_with_storage_base_guard_v4.py',
 'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pat in [('tools','*E912*'),('data/metadata','E912*'),('results/E912','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pat)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for path in paths:
 if path.endswith('.py'):ast.parse((R/path).read_text(encoding='utf8'))
runtime_paths={sys.executable};no_file=[]
for module in [json,hashlib,math]:
 path=getattr(module,'__file__',None)
 if type(path)is str and Path(path).is_file():runtime_paths.add(path)
 else:no_file.append(module.__name__)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E912_freeze_v1',registration_commit=commit,
 bindings={path:io.sha(path)for path in sorted(paths)},runtime_files=[dict(path=path,sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())for path in sorted(runtime_paths)],
 no_file_or_builtin_modules=no_file,selected_runtime_fingerprints_not_full_environment=True,before_actual4x4_enumeration=True,
 separate_graph_and_score_summary_interpretations_qualified=True,synthetic_only=True))
print('E912 qualified code/fixtures/inputs/selected runtime frozen before actual4x4.')
