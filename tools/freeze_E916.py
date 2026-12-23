from pathlib import Path
import sys,ast,subprocess,hashlib,json,urllib.parse,html,ipaddress
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E916_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_synthetic_only']and q['actual_E915_semantic_reads']==q['network_requests']==0
assert len(q['cases'])>=50 and len(q['fresh_entries'])==6 and len(q['driver_cases'])==5 and len(q['owned_controls'])==3
tags=['OP_E916_methods_preparation_v1','OP_E916_separate_inputs_v1','OP_E916_registration_v1','OP_E916_build_v1','OP_E916_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E916.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/run_with_storage_base_guard_v4.py',
 'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pat in [('tools','*E916*'),('data/metadata','E916*'),('results/E916','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pat)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
runtime_paths={sys.executable}
for module in [json,hashlib,urllib.parse,html,ipaddress]:
 path=getattr(module,'__file__',None)
 if path and Path(path).is_file():runtime_paths.add(path)
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E916_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime_paths)],
 selected_runtime_fingerprints_not_full_environment=True,before_actual_local_semantic_selection=True,separate_fixed_metadata_witnesses_preserved=True))
print('E916 qualified local-source contract/selector/entry code frozen before target selection.')
