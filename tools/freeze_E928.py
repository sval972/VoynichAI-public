from pathlib import Path
import sys,ast,subprocess,hashlib,json,datetime,re,ipaddress,urllib.parse,urllib.request,urllib.error,http.client,ssl,socket
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E928_io as io
r=io.read(io.REG);assert r['URL']==io.URL and r['observed_title']==io.TITLE and r['entity_byte_cap']==io.CAP
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');assert q['status']=='PASS'and q['owned_only']and q['network_requests']==0
assert len(q['header_cases'])>=35 and len(q['metadata_cases'])>=60 and len(q['capture_cases'])==11 and len(q['strict_source_refusals'])==6 and len(q['fresh_full_driver_final_entries'])==7 and len(q['real_partial_controls'])==6 and q['standalone_success']and q['full_final_write_strict_reread']and q['firstmatch_and_titlecoverage_qualified']and q['unsafe_URL_and_abstract_omitted']and q['oversizeprojection_refuses_no_shorter_rerender']
tags=['OP_E928_title_preparation_v1','OP_E928_registration_v1','OP_E928_build_v1','OP_E928_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/independent_audit.json').exists()and not io.local('results/E917/v1/independent_audit.json').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E928.py']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E928*'),('data/metadata','E928*'),('results/E928','*')]:paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re,ipaddress,urllib.parse,urllib.request,urllib.error,http.client,ssl,socket]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E928_freeze_v1',registration_commit=commit,bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime)],before_actual_single_TLS_GET=True,query_metadata_headers_and_complete_final_path_qualified=True,selected_runtime_fingerprints_not_full_environment_or_CA_store=True,publisher_deposit_not_independent_paper_or_annotation_truth=True))
print('E928 exactquery/metadata-title-DOI rules/qualifiedcode/selectedruntime frozen before singleGET.')
