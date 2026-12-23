from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E945_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
assert io.sha(r['source_PDF_path'])==r['source_PDF_SHA256'];premise='results/E942/v1/independent_audit.json';assert io.read(premise)['P1']=='FIRST_PAGE_TEXT_LITERAL_COVERAGE_ONLY'and io.read(premise)['prediction_pass']is True
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['no_actual_source_window_or_human_reading']and q['all_owned_children_ended']and len(q['real_actor_partial_controls_BOTH_positions_BOTH_phases'])==12
tags=['OP_E945_intro_history_v1','OP_E945_registration_v1','OP_E945_build_v1','OP_E945_qualifier_build_v1','OP_E945_qualification_v1']
for tag in tags:io.guard(tag)
assert all(not io.local(io.BASE+'/'+p).exists()for p in ['window_config.json','window','window_audit.json','claims','reading','human_claim_ledger.json','independent_audit.json'])and not io.local('results/E942/v1/qualification/v3/run_positive_final.json').exists()
for scope in ['E937','E939','E940']:assert all(not io.local(p).exists()for p in io.read('data/metadata/'+scope+'_exposure_log.json')['conditional_original_missing_paths'])
for scope in ['E939','E940']:assert list(io.local('results/'+scope+'/v1/run/metadata').iterdir())==[]
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E945.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes(),p
paths=set(r['bindings'])|{io.REG,premise,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E945*'),('data/metadata','E945*'),('experiments','E945*'),('results/E945','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re]};io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E945_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_windows_or_reading=True,full_shared_builder_claim_final_flow_qualified=True,known_firstpage_coverage_premise_not_historical_authentication=True,one_human_semantics_not_independently_certified=True,no_network_PDFparse_render_or_dataadmission=True,selected_runtime_fingerprints_not_full_environment=True));print('E945 independently qualified exactsection/claim/fullflow frozen before source construction and reading.')
