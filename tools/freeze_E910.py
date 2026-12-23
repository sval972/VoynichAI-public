from pathlib import Path
import sys,ast,subprocess,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E910_io as io
r=io.read(io.REG)
for p,h in r['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification.json');b=io.read(io.BASE+'/qualification/bounds/qualification.json');l=io.read(io.BASE+'/qualification/links/qualification.json')
assert q['status']=='PASS'and q['source_free']and q['actual_fixture_page_count']==32 and q['actual_rendered_fixture_frames']==16
assert len(q['actual_stage_cases'])==6 and len(q['actual_recorder_cases'])==8 and len(q['owned_renderer_controls'])==4 and q['independent_gate_and_corruption_cases']
assert q['actual_book_source_render_or_views']==q['network_requests']==0
assert b['status']=='PASS'and len(b['cases'])==12 and l['status']=='PASS'and l['source_free']and len(l['cases'])>=40
tags=['OP_E910_source_order_preparation_v1','OP_E910_registration_v1','OP_E910_build_v1','OP_E910_links_v1',
 'OP_E910_frames_v1','OP_E910_bounds_build_v1','OP_E910_bounds_v1']
for tag in tags:io.guard(tag)
for p in [io.BASE+'/work',io.BASE+'/observations',io.BASE+'/independent_audit.json',io.BASE+'/independent_pre_view_audit.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for p in [io.REG,r['protocol_path'],'tools/register_E910.py']:
 assert subprocess.run(['git','show',commit+':'+p],cwd=R,capture_output=True,check=True).stdout==(R/p).read_bytes()
raw=r['source_path'];paths=(set(r['bindings'])-{raw})|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E841_io.py',
 'tools/E841_render_process.py','tools/E908_contract.py','tools/E908_reference.py',
 'tools/LR154_verify.py','tools/LR154_io.py','tools/LR154_reference.py','tools/LR154_entity.py',
 'tools/E781_contract.py','tools/E781_reference.py','tools/run_with_storage_base_guard_v4.py','tools/project_stream_hash_OP.py',
 'tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py'}
for folder,pat in [('tools','*E910*'),('data/metadata','E910*'),('results/E910','*')]:
 paths.update(p.relative_to(R).as_posix()for p in(R/folder).rglob(pat)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for p in paths:
 if p.endswith('.py'):ast.parse((R/p).read_text(encoding='utf8'))
prior=io.read('data/metadata/E909_code_freeze.json');runtime=[]
for f in prior['runtime_files']:
 p=Path(f['path']);h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==f['sha256'],f['path']
 runtime.append(dict(path=str(p),bytes=p.stat().st_size,sha256=h))
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E910_freeze_v1',registration_commit=commit,
 bindings={p:io.sha(p)for p in sorted(paths)},raw_source_bindings={raw:io.sha(raw)},runtime_files=runtime,
 prior_payload_separate_from_release_staging=True,before_actual_source_render_or_views=True,
 independent_pair_locator_and_full_view_gate_qualified=True,
 selected_runtime_fingerprints_not_complete_OS_native_inventory=True))
print('E910 qualified discovery/frame/gate code and runtimes frozen before source.')
