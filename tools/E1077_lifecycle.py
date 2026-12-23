import sys,os,subprocess,json
from tools import E1077_io as io
from tools.E1047_lifecycle import runtime
def freeze():
 q=io.read('data/metadata/E1077_qualification.json');assert q['status']=='PASS';io.guard('OP_E1077_qualification_v1');j=io.read('data/metadata/E1077_capture_qualification_v1.json');assert j['status']=='PASS_OWNED_V8_ONLY'and j['actual_managed_calls']==0 and j['capture_code_SHA256']==io.sha('data/metadata/E1077_capture_code.js.txt')and j['test_source_SHA256']==io.sha(j['test_source_path'])
 for name in [io.REG,'data/metadata/E1077_qualification.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 io.original();s=io.read(io.SPEC)
 for p in [s['raw'],s['original'],s['capture_receipt'],io.BASE+'/run',io.BASE+'/raw',io.BASE+'/tool_intent.json']:assert not io.local(p).exists()
 io.write(io.BASE+'/actual_config.json',dict(problem=s));paths=set(io.read(io.REG)['bindings'])|{io.REG}|set(q['bindings'])
 for folder,pattern in [('tools','*E1077*'),('data/metadata','E1077*'),('experiments','E1077*'),('results/E1077','*'),('logs/storage_resume_2026_10_03','OP_E1077*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
 paths-={'logs/storage_resume_2026_10_03/OP_E1077_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1077_freeze_v1_guard.json'}
 paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/OP012_io.py','tools/E1074_partial_preservation.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
 io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1077_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=runtime(),runtime_version=sys.version,actual_managed_calls=0));print('E1077 qualified inputs/capture/encoders/code/runtime frozen; no source call.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1077_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1077 committed release verified; sole-call authorization stage permitted.')
def prepare():
 io.inputs();io.guard('OP_E1077_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['inputs_identity_after']and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 p=a['projection'];raw=(p['view']if p is not None and p['view']is not None else'E1077 UNASSESSED RETURN CONTRACT; NO SOURCE VIEW.\n').encode('ascii');assert 0<len(raw)<=io.read(io.SPEC)['view_cap'];root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True,source_view=int(p is not None and p['view']is not None)));print('E1077 whole bounded documentation view prepared; source not human displayed yet.')
def record():
 io.inputs();io.guard('OP_E1077_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();r=io.read(root+'/original_tool_return.json');assert len(raw)==i['bytes']<=24576 and io.sha(i['path'])==i['SHA256']and type(r['exit_code'])is int and r['exit_code']==0 and not r.get('session_id')and type(r['output'])is str and r['output'].encode('ascii')==raw
 io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json'),source_views=i['source_view']));print('E1077 complete exact original view return verified once.')
