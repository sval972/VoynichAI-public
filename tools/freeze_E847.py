from pathlib import Path
import sys,ast,hashlib,json,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E847_io as io
from tools.E847_preflight_v2 import validate
reg=io.read('data/metadata/E847_preregistration.json');assert reg['fixed_PDF_pages']==list(range(9,15)) and reg['expected_page_count']==21 and reg['geometry_max_dimension_difference_points']=='0.001'
assert validate(reg,io.read('logs/storage_resume_2026_10_03/E847_registration_v1_guard.json'),io.read('logs/storage_resume_2026_10_03/E847_qualification_v2_guard.json'))
for p,h in reg['bindings'].items():assert io.sha(p)==h,p
q=io.read(io.BASE+'/qualification_v2.json');assert q['status']=='PASS' and q['source_free'] and q['negative_final_branches_qualified'] and len(q['actual_stage_driver_cases'])==8 and len(q['actual_recorder_cases'])==7 and len(q['real_owned_render_process_cases'])==4
failure=io.read('data/metadata/E847_source_free_failure_v1.json')
for p,h in failure['original_code_sha256'].items():assert io.sha(p)==h,p
for p in [io.BASE+'/work',io.BASE+'/observations',io.BASE+'/independent_audit.json']:assert not io.local(p).exists()
commit=subprocess.run(['git','log','-1','--format=%H','--','data/metadata/E847_preregistration.json'],cwd=R,check=True,capture_output=True,text=True).stdout.strip();assert len(commit)==40
for p in ['data/metadata/E847_preregistration.json','experiments/E847_PALEOGRAPHY_FIGURE_PROVENANCE_PROTOCOL.md','tools/register_E847.py','logs/storage_resume_2026_10_03/E847_registration_v1_guard.json']:assert subprocess.run(['git','show',commit+':'+p],cwd=R,check=True,capture_output=True).stdout==io.local(p).read_bytes()
paths=[p.relative_to(R).as_posix() for p in (R/'tools').glob('*E847*.py')]+['tools/E844_io.py','tools/E843_io.py','tools/E841_io.py','tools/E841_render_process.py','tools/E839_contract_v3.py','tools/E839_reference_v3.py','tools/E839_identity_v3.py','tools/E839_identity_reference_v3.py','tools/E846_view_contract.py','tools/run_with_storage_base_guard_v4.py','data/metadata/E847_preregistration.json','data/metadata/E847_adapter_build_manifest.json','data/metadata/E847_source_free_failure_v1.json','experiments/E847_PALEOGRAPHY_FIGURE_PROVENANCE_PROTOCOL.md']
paths+=['logs/storage_resume_2026_10_03/'+t+x for t in ['E847_registration_v1','E847_qualification_v1','E847_qualification_v2'] for x in ['.log','_guard.json']]
paths += [p.relative_to(R).as_posix() for p in (R/'results/E847').rglob('*') if p.is_file()]
for p in paths:
 if p.endswith('.py'):ast.parse(io.local(p).read_text(encoding='utf8'),filename=p)
runtime={}
for f in io.read('data/metadata/E846_code_freeze.json')['runtime_files']:
 assert hashlib.sha256(Path(f['path']).read_bytes()).hexdigest()==f['sha256'];runtime[f['path']]=f
for home in [Path(sys.executable).parent,Path(io.BUNDLED).parent]:
 for rel in ['Lib/decimal.py','DLLs/_decimal.pyd']:
  p=home/rel
  if p.is_file():runtime[p.as_posix()]=dict(path=p.as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
io.write('data/metadata/E847_code_freeze.json',dict(utc=io.now(),before_real_geometry_render_or_views=True,registration_commit=commit,registration_commit_verified_by_four_git_show_byte_checks=True,qualified_edition='v2safegeometrycomparison',qualification_guard_tag='E847_qualification_v2',original_source_free_v1_failure_preserved=True,bindings={p:io.sha(p) for p in paths},runtime_files=list(runtime.values()),selected_runtime_fingerprints_not_full_machine_inventory=True,no_native_feature_adoption=True))
print(json.dumps(dict(files=len(paths),runtime=len(runtime),checks=q['case_count'],registration_commit=commit)))
