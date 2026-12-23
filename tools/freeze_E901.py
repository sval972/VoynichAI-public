from pathlib import Path
import sys,ast,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E901_io import read,write,sha,now,guard,REG,FREEZE
r=read(REG)
amend=read('data/metadata/E901_storage_amendment_v2.json')
assert amend['original_registration_SHA256']==sha(REG) and amend['revised_cap']==8*2**20
assert amend['amendment_SHA256']==sha(amend['amendment_path'])
for p,h in r['bindings'].items():assert sha(p)==h,p
assert read('results/E901/v1/qualification.json')['status']=='PASS'
assert read('results/E901/v1/policy_qualification/receipt.json')['status']=='PASS'
tags=['OP_E901_history_v1','OP_E901_registration_v1','OP_E901_qualification_v1','OP_E901_policy_qualification_v1','OP_E901_storage_amendment_v2']
for t in tags:guard(t)
assert not (R/'results/E901/v1/run').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [REG,r['protocol_path'],'tools/register_E901.py']:
    assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{REG,'tools/E896_common.py','tools/run_with_storage_base_guard_v4.py',
 amend['amendment_path'],
 'tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/project_stream_hash_OP.py',
 'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for parent,pattern in [('tools','*E901*'),('data/metadata','E901*'),('results/E901','*')]:
    paths.update(p.relative_to(R).as_posix() for p in (R/parent).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
for t in tags:
    paths.update('logs/storage_resume_2026_10_03/'+t+s for s in ['.log','_guard.json'])
for p in paths:
    if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
runtime=[dict(path=sys.executable,sha256=hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest())]
write(FREEZE,dict(utc=now(),completed_freeze_guard_tag='OP_E901_freeze_v1',registration_commit=commit,
    bindings={p:sha(p) for p in sorted(paths)},runtime_files=runtime,
    qualification_cases=20,audit_hook_negative_cases=4,
    before_real_metadata_extraction=True,raw_frame_and_corpus_closed=True,
    effective_generated_artifact_cap=amend['revised_cap'],storage_amendment_preserves_original_registration=True))
print('Qualified E901 metadata-only code/input release frozen.')
