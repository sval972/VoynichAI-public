import os,sys,subprocess
from tools import E1059_io as io

def freeze():
 q=io.read('data/metadata/E1059_qualification.json');assert q['status']=='PASS';io.guard('OP_E1059_qualification_v1')
 for name in [io.REG,'data/metadata/E1059_qualification.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 plan=io.plan();assert not io.local(plan['new_paper']).exists();cfg=dict(plan=plan,faults={});io.validate(cfg,False);io.write(io.BASE+'/actual_config.json',cfg);io.storage();paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1059_qualification.json'}|set(q['bindings'])
 for folder,pattern in [('tools','*E1059*'),('data/metadata','E1059*'),('experiments','E1059*'),('results/E1059','*'),('logs/project_state_archives','*E1059*'),('logs/storage_resume_2026_10_03','OP_E1059*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file())
 paths-={'logs/storage_resume_2026_10_03/OP_E1059_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1059_freeze_v1_guard.json'};paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1000_frame_B.py','tools/E1047_lifecycle.py','tools/E1054_io.py','tools/OP012_io.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_paper_built=False,completed_freeze_guard_tag='OP_E1059_freeze_v1'));print('E1059 qualified retrospective claims/context/template/input/runtime frozen; paper absent.')

def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1059_freeze_v1');f=io.read(io.FREEZE);assert io.runtime()==f['runtime_files'];verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1059 committed release verified; internal selected-claim build/audit permitted.')

def actual():
 from tools.E1059_driver import run
 io.verify();gate=io.guard('OP_E1059_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['creator_pid']==gate['worker_pid']and permit['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];io.storage();io.write(io.BASE+'/build_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json'),build_ordinal=1));a=run(io.BASE+'/actual_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/build_intent.json']});io.verify();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='PASS_SELECTED_CLAIMS_CONTEXT_LINEAGE_LINKS'and a['input_identity_after']and a['all_owned_children_ended'];print('E1059 internal edition/full claim-prefix/context/lineage/link audit complete; no empirical experiment.')

def prepare():
 io.verify();io.guard('OP_E1059_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['P1']=='PASS_SELECTED_CLAIMS_CONTEXT_LINEAGE_LINKS'and a['all_owned_children_ended']and a['input_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1059 one bounded internal audit aggregate prepared; no source or manuscript body display.')

def record():
 io.verify();io.guard('OP_E1059_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=2048 and io.sha(i['path'])==i['SHA256'];assert io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1059 exact complete original authored audit aggregate receipt verified.')
