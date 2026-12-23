from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re,ssl,urllib.request,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E951_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');z=io.read(io.BASE+'/outer_qualification.json')
assert q['status']==z['status']=='PASS'and q['network_requests']==z['network_requests']==0 and q['all_owned_children_ended']and z['all_owned_children_ended']
assert len(q['pure_text_cases'])>=30 and len(q['pure_outline_cases'])>=40 and len(q['header_cases'])>=16 and len(q['real_PDF_partial_controls_BOTH_positions'])==6 and len(q['real_request_partial_controls'])==3 and q['headerless_completefailure_and_bodyclock_pass']
required={'positive','negative','missing_name','no_outline','missing_heading','long_prefix','encrypted','one_page','seven_pages','zero_pages','invalid_PDF','headerless','bad_MIME','status','length_mismatch','cap'}
assert required=={x['name']for x in q['fresh_full_final_entries']}and len(z['cases'])==4 and len(z['strict_refusals'])==5
tags=['OP_E951_registration_v1','OP_E951_build_v1','OP_E951_driver_build_v1','OP_E951_qualification_build_v1','OP_E951_qualification_v1','OP_E951_outer_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()
assert not io.local('results/E942/v1/qualification/v3/run_positive_final.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
for scope in ['E939','E940']:assert list(io.local('results/'+scope+'/v1/run/metadata').iterdir())==[]
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E951.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==io.local(p).read_bytes(),p
old_runtime='data/metadata/E942_selected_bundle_runtime.json';selected=io.read(old_runtime)['runtime_files']
for f in selected:assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256']
io.write('data/metadata/E951_selected_bundle_runtime.json',dict(utc=io.now(),runtime_files=selected,verified_against_prior_selected_fingerprints=old_runtime,prior_manifest_SHA256=io.sha(old_runtime),existing_runtime_only=True,selected_fingerprints_not_full_environment=True,no_source_PDF_processing=True))
paths=set(r['bindings'])|{io.REG,old_runtime,'tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E896_common.py'}
for folder,pattern in [('tools','*E951*'),('data/metadata','E951*'),('experiments','E951*'),('results/E951','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text('utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re,ssl,urllib.request,urllib.parse]};files={x['path']:x['sha256']for x in selected}
files.update({p:hashlib.sha256(Path(p).read_bytes()).hexdigest()for p in runtime})
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E951_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=h)for p,h in sorted(files.items())],before_first_approved_context_source_request=True,first_actual_exec_context='require_escalated',no_default_fallback=True,composite_final_write_and_strict_reread_qualified=True,outer_owned_positive_full_final_qualified=True,real_network_request_not_pretested=True,no_render_image_dataset_or_native_admission=True,selected_runtime_fingerprints_not_full_environment_or_CA_store=True))
print('E951 composite source-free qualification PASS; exact source scope frozen before first approved-context request.')
