from pathlib import Path
import sys,ast,subprocess,json,hashlib,datetime,re,ssl,html.parser,urllib.request,urllib.parse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E937_io as io
r=io.read(io.REG)
for path,h in r['bindings'].items():assert io.sha(path)==h,path
q=io.read(io.BASE+'/qualification.json');b=io.read(io.BASE+'/fullpath_qualification.json');assert q['status']==b['status']=='PASS'and q['network_requests']==b['network_requests']==0 and q['owned_only']and b['owned_only']
assert len(b['injected_real_process_partial_controls_BOTH_positions'])==6 and len(b['INK_only_claim_full_final_cases'])==6 and len(b['word_boundary_cases'])==2 and b['all_owned_children_ended']
tags=['OP_E937_release_preparation_v1','OP_E937_scope_decision_v2','OP_E937_registration_v1','OP_E937_build_v1','OP_E937_qualification_v1','OP_E937_fullpath_qualification_v1']
for tag in tags:io.guard(tag)
assert not io.local(io.RAW).exists()and not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/extraction').exists()
commit=subprocess.run(['git','log','-1','--format=%H','--',io.REG],cwd=R,capture_output=True,text=True,check=True).stdout.strip()
for path in [io.REG,r['protocol_path'],'tools/register_E937.py']:assert subprocess.run(['git','show',commit+':'+path],cwd=R,capture_output=True,check=True).stdout==io.local(path).read_bytes(),path
paths=set(r['bindings'])|{io.REG,'tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v4.py','tools/research_checkpoint_helpers_scoped_v6_stream.py','tools/prepare_frozen_scope_stage_OP_v2.py','tools/stage_completed_scope_OP_v5_stream.py','tools/E918_controller.py','tools/E918_io.py'}
for folder,pattern in [('tools','*E937*'),('data/metadata','E937*'),('results/E937','*')]:paths.update(p.relative_to(R).as_posix()for p in io.local(folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
for tag in tags+['OP_E937_scope_decision_v1']:paths.update('logs/storage_resume_2026_10_03/'+tag+s for s in ['.log','_guard.json'])
for path in paths:
 if path.endswith('.py'):
  if path in r['preserved_nonexecutable_preparation_sources']:
   try:ast.parse(io.local(path).read_text('utf8'))
   except SyntaxError:pass
   else:raise AssertionError('preserve original invalid preparation source')
  else:ast.parse(io.local(path).read_text('utf8'))
runtime={sys.executable}|{m.__file__ for m in [json,hashlib,datetime,re,ssl,html.parser,urllib.request,urllib.parse]}
io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E937_freeze_v1',registration_commit=commit,bindings={path:io.sha(path)for path in sorted(paths)},runtime_files=[dict(path=path,sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest())for path in sorted(runtime)],before_request_or_reading=True,INK_only_year_scope_full_final_and_BOTH_partial_positions_qualified=True,shared_HTMLParser_not_independent_source_or_semantic_review=True,preserved_nonexecutable_preparation_sources=r['preserved_nonexecutable_preparation_sources'],selected_runtime_fingerprints_not_full_environment_or_TLS_trust_store=True))
print('E937 qualifiedexactroute/window/INKmeaning-TRAINgates/newcode frozen before source request.')
