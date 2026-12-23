from pathlib import Path
import sys,ast,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E909_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');b=io.read(io.BASE+'/qualification/bounds/qualification.json')
assert q['status']=='PASS'and q['source_free']and len(q['actual_stage_cases'])==6 and len(q['actual_strictbyte_recorder_cases'])==8 and len(q['real_owned_renderer_controls'])==4 and q['actual_original_book_render_or_views']==0
assert b['status']=='PASS'and len(b['cases'])==12
tags=['OP_E909_fixed_frontmatter_preparation_v1','OP_E909_registration_v1','OP_E909_build_v1','OP_E909_qualification_v1','OP_E909_bounds_v1']
for t in tags:io.guard(t)
for p in [io.BASE+'/work',io.BASE+'/observations',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E909.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
raw=r['source_path']
paths=(set(r['bindings'])-{raw})|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E841_io.py',
 'tools/E841_render_process.py','tools/E908_contract.py','tools/E908_reference.py',
 'tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/LR154_entity.py',
 'tools/E781_contract.py','tools/E781_reference.py','tools/run_with_storage_base_guard_v4.py',
 'tools/project_stream_hash_OP.py','tools/research_checkpoint_helpers_scoped_v6_stream.py',
 'tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pattern in [('tools','*E909*'),('data/metadata','E909*'),('results/E909','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for t in tags:paths.update('logs/storage_resume_2026_10_03/'+t+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
prior=io.read('data/metadata/E852_code_freeze.json');runtime=[]
for f in prior['runtime_files']:
 p=Path(f['path']);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==f['sha256'],f['path']
 runtime.append(dict(path=str(p),bytes=p.stat().st_size,sha256=h))
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E909_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},raw_source_bindings={raw:io.sha(raw)},runtime_files=runtime,
 ignored_prior_payload_separate_from_release_staging=True,same_selected_E852_runtimes_freshly_rehashed=True,
 before_actual_source_render_or_views=True,qualified_sourcefree_full_render_and_recorder_failures=True,
 no_source_pixels_yet=True,selected_fingerprints_not_complete_OS_native_dependency_inventory=True))
print('E909 qualified fixed-window code/runtime frozen before source render/view.')
