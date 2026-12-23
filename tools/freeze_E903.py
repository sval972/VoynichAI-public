from pathlib import Path
import sys
import ast
import subprocess
import hashlib
import json
import re
import datetime
R = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R))
from tools.E903_io import read, write, sha, now, guard, REG, FREEZE, BASE
r = read(REG)
for p, h in r['bindings'].items():
    assert sha(p) == h, p
assert read(BASE+'/qualification.json')['status'] == 'PASS'
tags = ['OP_E903_history_v1','OP_E903_registration_v1','OP_E903_qualification_v1']
for tag in tags:
    guard(tag)
assert not (R/BASE/'raw').exists()
commit = subprocess.run(['git','log','-1','--format=%H','--',REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [REG,r['protocol_path'],'tools/register_E903.py']:
    assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout == (R/p).read_bytes()
paths = set(r['bindings']) | {REG,'tools/E896_common.py','tools/project_stream_hash_OP.py',
    'tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
    'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for parent, pattern in [('tools','*E903*'),('data/metadata','E903*'),('results/E903','*')]:
    paths.update(p.relative_to(R).as_posix() for p in (R/parent).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
for tag in tags:
    paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
    if p.endswith('.py'):
        ast.parse((R/p).read_text(encoding='utf8'))
runtime_paths = {sys.executable} | {m.__file__ for m in [json,hashlib,re,datetime]}
runtime = [dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest()) for p in sorted(runtime_paths)]
write(FREEZE,dict(utc=now(),completed_freeze_guard_tag='OP_E903_freeze_v1',registration_commit=commit,
    bindings={p:sha(p) for p in sorted(paths)},runtime_files=runtime,before_search=True,
    full_fresh_process_qualified=True,remote_tool_backend_not_fingerprinted=True))
print('E903 code/tool plan/local runtime and literal-window criteria frozen before search.')
