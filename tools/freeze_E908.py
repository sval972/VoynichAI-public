from pathlib import Path
import sys,ast,subprocess,hashlib,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E908_io import read,write,sha,now,guard,REG,FREEZE,BASE,PDF,XML
r=read(REG)
for p,h in r['bindings'].items():assert sha(p)==h,p
q=read(BASE+'/qualification.json');b=read(BASE+'/qualification/final_branches/qualification.json')
assert q['status']=='PASS'and q['source_free']and q['actual_source_PDF_XML_parses']==q['real_network_requests']==0
assert q['actual_Poppler_pypdf_XML_fixtures']==3 and len(q['actual_reader_cases'])==5 and len(q['real_owned_process_controls'])==3
assert b['status']=='PASS'and len(b['actual_same_command_required_failure_cases'])==3
tags=['OP_E908_local_structure_preparation_v1','OP_E908_registration_v1','OP_E908_build_v1',
 'OP_E908_qualification_v1','OP_E908_final_branches_v1']
for tag in tags:guard(tag)
assert not(R/BASE/'run').exists()and not(R/BASE/'independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [REG,r['protocol_path'],'tools/register_E908.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=(set(r['bindings'])-{PDF,XML})|{REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E841_io.py',
 'tools/LR154_verify.py','tools/LR154_reference.py','tools/LR154_io.py','tools/LR154_entity.py',
 'tools/E781_contract.py','tools/E781_reference.py','tools/run_with_storage_base_guard_v4.py',
 'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
 'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E908*'),('data/metadata','E908*'),('results/E908','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
prior=read('data/metadata/E851_code_freeze.json');runtime=[]
for f in prior['runtime_files']:
 p=Path(f['path']);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==f['sha256'],f['path']
 runtime.append(dict(path=str(p),bytes=p.stat().st_size,sha256=h))
write(FREEZE,dict(utc=now(),completed_freeze_guard_tag='OP_E908_freeze_v1',registration_commit=commit,
 bindings={p:sha(p)for p in sorted(paths)},raw_source_bindings={p:sha(p)for p in [PDF,XML]},
 ignored_prior_payload_hashes_separate_from_release_staging_paths=True,runtime_files=runtime,
 pypdf_version=prior['pypdf_version'],same_selected_E851_runtimes_freshly_rehashed=True,
 before_actual_source_PDF_XML_parse=True,qualified_fresh_entry_and_failure_paths=True,
 selected_fingerprints_not_complete_OS_native_dependency_inventory=True))
print('E908 qualified metadata implementation/runtime frozen before actual parse.')
