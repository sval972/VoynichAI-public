import os,sys,json,subprocess
from tools import E1062_io as io
def public(a):
 p=a['projection'];return dict(P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],complete_ledgers_identical=a['complete_ledgers_identical'],projection=None if p is None else{k:v for k,v in p.items()if k not in ['boundary_witnesses']},actual_reviewer_data_used=False,actual_reviewer_count=0)
def render(a):
 raw=('E1062 SOURCE-FREE THIRD-READER CALIBRATION DESIGN ONLY.\n'+json.dumps(public(a),sort_keys=True,separators=(',',':'))+'\nNo actual annotations, physical accuracy, native reading or decipherment.\n').encode('ascii');assert 0<len(raw)<=4096;return raw
def exact_return(r,raw):return type(r)is dict and type(r.get('exit_code'))is int and r['exit_code']==0 and not r.get('session_id')and type(r.get('output'))is str and r['output'].encode('ascii')==raw
def freeze():
 q=io.read('data/metadata/E1062_qualification.json');assert q['status']=='PASS';io.guard('OP_E1062_qualification_v1')
 for name in [io.REG,'data/metadata/E1062_qualification.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 assert io.no_partial_backfill()and not io.local(io.BASE+'/run').exists();io.write(io.BASE+'/actual_config.json',dict(problem=io.read(io.SPEC)));paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1062_qualification.json'}|set(q['bindings'])
 for folder,pattern in [('tools','*E1062*'),('data/metadata','E1062*'),('experiments','E1062*'),('results/E1062','*'),('logs/storage_resume_2026_10_03','OP_E1062*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
 paths-={'logs/storage_resume_2026_10_03/OP_E1062_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1062_freeze_v1_guard.json'}
 paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E991_ledger_io.py','tools/OP012_io.py','tools/E1054_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1062_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_grid_runs=0,actual_reviewer_data_used=False));print('E1062 qualified exact models/grid/analytic proof/context/code/runtime frozen.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1062_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1062 committed release verified; exact source-free grid permitted.')
def actual():
 from tools.E1062_driver import run
 io.verify();g=io.guard('OP_E1062_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];io.storage();io.write(io.BASE+'/analysis_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),once=True,launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json')));a=run(io.BASE+'/actual_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/analysis_intent.json']});io.write(io.BASE+'/independent_audit.json',a);io.verify();io.storage();assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['complete_ledgers_identical']and a['all_owned_children_ended']and a['projection']['candidate_count']==3645;print('E1062 whole exact source-free calibration grid and witnesses complete; no actual reader data.')
def prepare():
 io.verify();io.guard('OP_E1062_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['inputs_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 raw=render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1062 bounded source-free result summary prepared; no actual annotation view.')
def record():
 io.verify();io.guard('OP_E1062_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=4096 and io.sha(i['path'])==i['SHA256']and exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1062 exact whole source-free result summary received once.')
