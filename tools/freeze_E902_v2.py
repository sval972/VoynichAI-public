from pathlib import Path
import sys,ast,subprocess,hashlib,json,urllib.request,http.client,ssl
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E902_io import read,write,sha,now,guard,REG,FREEZE,BASE
r=read(REG)
for p,h in r['bindings'].items():assert sha(p)==h,p
q=read(BASE+'/qualification.json');assert q['status']=='PASS'and q['source_free_no_network']
tags=['OP_E902_history_v1','OP_E902_registration_v1','OP_E902_qualification_v1']
for tag in tags:guard(tag)
assert not (R/BASE/'run').exists()and not(R/'data/raw/catalogue/E902/entity.bin').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [REG,r['protocol_path'],'tools/register_E902.py']:
    assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
paths=set(r['bindings'])|{REG,'tools/E896_common.py','tools/run_with_storage_base_guard_v4.py',
 'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
 'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for parent,pattern in [('tools','*E902*'),('data/metadata','E902*'),('results/E902','*')]:
    paths.update(p.relative_to(R).as_posix()for p in (R/parent).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
paths.update(['logs/storage_resume_2026_10_03/OP_E902_freeze_v1_guard.json','logs/storage_resume_2026_10_03/OP_E902_freeze_v1.log'])
for p in paths:
    if p=='tools/freeze_E902.py':
        failed=read('data/metadata/E902_freeze_sourcefree_failure_v1.json')
        assert sha(p)==failed['original_freezer_SHA256']
        try:ast.parse((R/p).read_text(encoding='utf8'))
        except SyntaxError:pass
        else:raise AssertionError('preserved failed edition changed')
    elif p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
files={sys.executable}|{m.__file__ for m in [json,urllib.request,http.client,ssl,ssl._ssl]}
runtime=[dict(path=p,sha256=hashlib.sha256(Path(p).read_bytes()).hexdigest())for p in sorted(files)]
write(FREEZE,dict(utc=now(),completed_freeze_guard_tag='OP_E902_freeze_v2',registration_commit=commit,
    bindings={p:sha(p)for p in sorted(paths)},runtime_files=runtime,
    selected_runtime_fingerprints_not_full_OS_or_trust_inventory=True,
    source_free_freeze_v1_failure_preserved=True,before_real_catalogue_GET=True,full_fresh_process_extraction_qualified=True,
    no_import_admission_or_OS_isolation_claim=True))
print('E902 qualified code/inputs/runtime and bounded renderer frozen before sole GET.')
