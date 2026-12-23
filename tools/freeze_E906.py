from pathlib import Path
import sys
import ast
import subprocess
import hashlib
import json
import urllib.request
import http.client
import ssl
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E906_io import read,write,sha,now,guard,REG,FREEZE,BASE
r=read(REG)
for p,h in r['bindings'].items():
    assert sha(p)==h,p
q=read(BASE+'/qualification.json')
assert q['status']=='PASS' and q['source_free_no_network']
tags=['OP_E906_selected_item_preparation_v1','OP_E906_registration_v1','OP_E906_build_v1','OP_E906_qualification_v2']
for tag in tags:
    guard(tag)
assert not(R/BASE/'run').exists() and not(R/'data/raw/item_metadata/E906/entity.bin').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [REG,r['protocol_path'],'tools/register_E906.py']:
    assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{REG,'tools/E896_common.py','tools/run_with_storage_base_guard_v4.py',
    'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
    'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py',
    'tools/E781_contract.py','tools/E781_reference.py','tools/E844_io.py','tools/E843_io.py',
    'tools/LR154_reference.py'}
for folder,pattern in [('tools','*E906*'),('data/metadata','E906*'),('results/E906','*')]:
    paths.update(p.relative_to(R).as_posix()for p in (R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
    paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
paths.update('logs/storage_resume_2026_10_03/OP_E906_qualification_v1'+s for s in ['.log','_guard.json'])
for p in paths:
    if p.endswith('.py'):
        ast.parse((R/p).read_text(encoding='utf8'))
runtime_paths={sys.executable}
no_file=[]
for m in [json,urllib.request,http.client,ssl,ssl._ssl]:
    p=getattr(m,'__file__',None)
    if type(p)is str and Path(p).is_file():
        runtime_paths.add(p)
    else:
        no_file.append(m.__name__)
runtime=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(runtime_paths)]
write(FREEZE,dict(utc=now(),completed_freeze_guard_tag='OP_E906_freeze_v1',registration_commit=commit,
    bindings={p:sha(p)for p in sorted(paths)},runtime_files=runtime,builtin_or_no_file_modules=no_file,
    before_real_catalogue_GET=True,full_fresh_process_extraction_qualified=True,
    selected_fingerprints_not_full_OS_or_trust_inventory=True,
    reviewed_network_execution_required=True,old_scope_failures_and_sources_unchanged=True))
print('E906 qualified new-work code/inputs/runtime frozen before sole reviewed query.')
