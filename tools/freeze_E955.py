from pathlib import Path
import sys,ast,json,hashlib,re,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E955_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');o=io.read(io.BASE+'/outer_qualification.json')
assert q['status']==o['status']=='PASS'and q['all_owned_children_ended']and o['all_owned_children_ended']and len(q['fresh_full_driver_entries'])==len(o['fresh_whole_outer_entries'])==4 and len(q['real_partial_controls_BOTH_positions'])==6 and len(o['failure_or_missing_or_deadline_refusals'])==5 and len(q['strict_JSON_refusals'])==4 and q['access_canary_and_Popen_Python_audit_controls']
tags=['OP_E955_registration_v1','OP_E955_stage_preparation_v1','OP_E955_build_v1','OP_E955_qualification_v1','OP_E955_outer_qualification_v1']
for tag in tags:io.guard(tag)
assert all(not io.local(io.BASE+'/'+p).exists()for p in ['audit_config.json','final_config.json','run','independent_audit.json','launch_permit.json'])
io.write(io.BASE+'/audit_config.json',dict(ledger_path='data/metadata/E955_lineage_ledger.json',cases_path='data/metadata/E955_owned_cases_plan.json',legacy_code_bindings={p:io.sha(p)for p in r['legacy_scientific_code_files']}))
io.write(io.BASE+'/final_config.json',dict(version='E955_IMMUTABLE_OUTER_V1',source=io.BASE+'/audit_config.json',out=io.BASE+'/run',dest=io.BASE+'/independent_audit.json'))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E955.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E918_controller.py','tools/E918_io.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/run_with_storage_base_guard_v4.py'}
for folder,pat in [('tools','*E955*'),('data/metadata','E955*'),('results/E955','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pat)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
 paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
 folder=io.local('logs/stage_dispatch/'+tag)
 if folder.is_dir():paths.update(p.relative_to(R).as_posix()for p in folder.iterdir()if p.is_file())
from tools.research_checkpoint_helpers import INDICES
current=sum(io.local(p).stat().st_size for p in paths);archive_reserve=sum(io.local(p).stat().st_size for p in INDICES);result_reserve=2**21
assert current+archive_reserve+result_reserve<r['scope_storage_cap']
snapshot='data/metadata/E955_resource_snapshot.json';io.write(snapshot,dict(utc=io.now(),conservative_bound_input_bytes=current,index_archive_reserve=archive_reserve,actual_result_and_seal_reserve=result_reserve,cap=r['scope_storage_cap'],bound_pass=True));paths.add(snapshot)
for p in paths:
 assert not any(io.local(p).is_relative_to(R/x)for x in ['data/raw','data/processed','data/images','literature/raw']),p
 if p.endswith('.py'):ast.parse(io.local(p).read_bytes().decode('utf8','strict'))
runtime={sys.executable}|{m.__file__ for m in [ast,json,hashlib,re]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E955_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],checked_stage_manifest='data/metadata/E955_stage_manifest.json',current_code_only_no_historical_execution_equivalence_claim=True,raw_owned_cases_and_hand_expectations_frozen=True,physical_paragraph_readiness_not_established_by_code_only=True,before_actual_audit=True,no_actual_corpus_or_source_query=True))
print('E955 qualified code/ledger/owned cases and immutable checked-stage inputs frozen before actual audit.')
