from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,time
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E918_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
for tag in ['OP_E918_registration_v1','OP_E918_build_fixtures_v1']:io.guard(tag)
assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/execution.json').exists()
assert not io.local('results/E917/v1/independent_audit.json').exists()
spec=io.read('data/metadata/E918_owned_cases.json');assert len(spec['cases'])==12
for c in spec['cases']:assert io.sha(c['source'])==c['source_SHA256']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E918.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py',
 'tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pat in [('tools','*E918*'),('data/metadata','E918*'),('results/E918','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pat)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in ['OP_E918_registration_v1','OP_E918_build_fixtures_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E918_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],
 before_fixture_execution=True,owned_fixture_expected_outcomes_frozen=True,source_free_experiment_is_end_to_end_qualification=True,
 preflight_AST_pass=True,no_claim_of_pre_execution_final_path_qualification=True,selected_runtime_fingerprints_not_full_environment=True))
print('E918 code and twelve owned-case expectations frozen before execution.')
