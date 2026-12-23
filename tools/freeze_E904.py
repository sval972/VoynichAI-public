from pathlib import Path
import sys
import ast
import subprocess
import hashlib
import json
import math
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
from tools.E904_io import read,write,sha,now,guard,REG,FREEZE,BASE
r=read(REG)
for p,h in r['bindings'].items():
    assert sha(p)==h,p
qualification=read(BASE+'/qualification.json')
assert qualification['status']=='PASS' and qualification['owned_synthetic_only'] and not qualification['real_retained_score_analysis']
assert read(BASE+'/reading_qualification.json')['status']=='PASS'
assert read(BASE+'/audit_qualification.json')['status']=='PASS'
tags=['OP_E904_registration_v1','OP_E904_qualification_v1','OP_E904_final_auditor_build_v1',
    'OP_E904_audit_qualification_v1','OP_E904_reading_qualification_v1']
for tag in tags:
    guard(tag)
assert not(R/BASE/'run').exists() and not(R/BASE/'reading').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [REG,r['protocol_path'],'tools/register_E904.py']:
    assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{REG,'tools/E896_common.py','tools/project_stream_hash_OP.py',
    'tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
    'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E904*'),('data/metadata','E904*'),('results/E904','*')]:
    paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
    paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
    if p.endswith('.py'):
        ast.parse((R/p).read_text(encoding='utf8'))
runtime_paths={sys.executable}
no_file=[]
for m in [json,math,hashlib]:
    path=getattr(m,'__file__',None)
    if type(path)is str and Path(path).is_file():
        runtime_paths.add(path)
    else:
        no_file.append(m.__name__)
runtime=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in sorted(runtime_paths)]
write(FREEZE,dict(utc=now(),completed_freeze_guard_tag='OP_E904_freeze_v1',registration_commit=commit,
    bindings={p:sha(p) for p in sorted(paths)},runtime_files=runtime,builtin_or_no_file_modules=no_file,
    selected_runtime_fingerprints_not_full_environment=True,before_real_class_withdrawal_arithmetic=True,
    full_fresh_process_and_scientific_qualifications_complete=True,no_new_inference_or_source=True))
print('E904 qualified retained-score intervention/code/inputs/runtime frozen before actual arithmetic.')
