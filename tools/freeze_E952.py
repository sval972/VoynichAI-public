from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E952_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
assert io.sha(r['source_PDF_path'])==r['source_PDF_SHA256']
premise='results/E951/v1/independent_audit.json';old=io.read(premise);assert old['P0']=='PASS_SCOPED_PROVENANCE'and old['prediction_pass']is False and all(v['identity']['features']['prediction_pass']is True and v['outline']['prediction_pass']is False for v in old['metadata']['extractor_versions'])
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/auxiliary_qualification.json')
assert q['status']==z['status']=='PASS'and q['owned_only']and q['no_actual_source_window_or_human_reading']and z['no_actual_source_windows_or_human_reading']and q['all_owned_children_ended']and z['all_owned_children_ended']
assert len(q['real_actor_partial_controls_BOTH_positions_BOTH_phases'])==12 and len(q['fresh_whole_builder_claim_final_entries'])==5 and len(z['fresh_isolated_controller_entries'])==2 and len(z['strict_refusals'])==5
assert any(x['name']=='old2016enum_refused'and x['status']=='REFUSED'for x in q['claim_cases'])
err=io.read('data/metadata/E952_lineage_boolean_erratum.json');assert err['corrected_value']is True and err['E951_combined_prediction_remains_False']and io.sha(err['original_lineage_path'])==err['original_lineage_SHA256']
tags=['OP_E952_source_preparation_v1','OP_E952_registration_v1','OP_E952_build_v1','OP_E952_qualification_v1','OP_E952_auxiliary_qualification_v1']
for tag in tags:io.guard(tag)
assert all(not io.local(io.BASE+'/'+p).exists()for p in ['window_config.json','window','window_audit.json','claims','reading','human_claim_ledger.json','independent_audit.json'])and not io.local('data/metadata/E952_human_reading_decisions.json').exists()
assert not io.local('results/E942/v1/qualification/v3/run_positive_final.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
sources={}
for spec in r['role_sources']:
 outline=next(dict(role=v['role'],**v['outline'])for v in old['metadata']['extractor_versions']if v['role']==spec['role']);sources[spec['role']]=dict(spec=spec,outline=outline)
io.write(io.BASE+'/window_config.json',dict(sources=sources))
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E952.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes(),p
paths=set(r['bindings'])|{io.REG,premise,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py'}
for folder,pattern in [('tools','*E952*'),('data/metadata','E952*'),('experiments','E952*'),('results/E952','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E952_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},local_source_files={r['source_PDF_path']:r['source_PDF_SHA256']},local_sources_preserved_not_Git_staging_or_clone_availability=True,runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_windows_or_reading=True,full_shared_builder_claim_final_flow_qualified=True,E951_identity_subpremise_not_upgrade_of_combined_False=True,lineage_boolean_erratum='data/metadata/E952_lineage_boolean_erratum.json',one_human_semantics_not_independently_certified=True,no_network_PDFparse_render_or_dataadmission=True,selected_runtime_fingerprints_not_full_environment=True))
print('E952 fixed local575/585 inputs and qualified complete workflow frozen; rawPDF separately verified/local-only; no actual interval construction or reading.')
