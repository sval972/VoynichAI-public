from pathlib import Path
import sys,subprocess,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E994_io as io
from tools.E994_document_contract import qualify
from tools.E989_release_classification import classify
reg=io.read(io.REG);assert reg['registration_edition']==2 and reg['new_claims']==34
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
for tag in ['OP_E994_registration_preparation_v2','OP_E994_registration_v2','OP_E994_stage_preparation_v2']:io.guard(tag)
failed=io.read('logs/storage_resume_2026_10_03/OP_E994_registration_v1_guard.json');assert failed['worker_returncode']==1
assert not io.local(io.PAPER).exists()and not io.local(io.BASE+'/claims.json').exists()and not io.local(io.FREEZE).exists()
io.local(io.BASE).mkdir(parents=True,exist_ok=True);q=qualify();assert q['status']=='PASS';io.write(io.BASE+'/document_contract_qualification.json',q)
old=io.read('results/E989/v1/release_classification_qualification.json');assert old['status']=='PASS'and old['classification_source_SHA256']==io.sha('tools/E989_release_classification.py')and old['invalid_active_tool_code_refused']and old['invalid_archived_python_retained_and_hashed_without_parse_or_execution']
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,reg['protocol_path'],'tools/register_E994_v2.py','tools/E994_claim_specs_v2.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes()
paths=set(reg['bindings'])|{io.REG,'papers/templates/E994_v017_template.md','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E994*.py'),('data/metadata','E994*'),('experiments','E994*'),('results/E994','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in ['OP_E994_registration_preparation_v2','OP_E994_registration_v2','OP_E994_stage_preparation_v2']:paths.update('logs/storage_resume_2026_10_03/'+tag+x for x in ['.log','_guard.json'])
paths.update(['experiments/E994_STAGE_PREPARATION_CORRECTION_NOTE.md','logs/storage_resume_2026_10_03/OP_E994_stage_preparation_v1.log','logs/storage_resume_2026_10_03/OP_E994_stage_preparation_v1_guard.json'])
classification=classify(paths,R);assert sum(io.local(p).stat().st_size for p in paths)<32*2**20
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E994_freeze_v1',registration_commit=commit,registration_edition=2,original_registration_v1_failed_unchanged=True,bindings=classification['bindings'],active_executable_code_paths=classification['active_executable_code_paths'],inert_hashed_artifact_paths=classification['inert_hashed_artifact_paths'],local_input_hash_bindings={},metadata_only_retrospective_no_new_source_or_experiment=True,before_new_paper_build=True))
print('E994 documentation code/selected-source contract frozen before build; original registration failure preserved.')
