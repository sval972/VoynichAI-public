import sys,os,subprocess
from tools import E1080_io as io
def parent():
 s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']<=s['body_cap']
 assert io.read('data/metadata/E1079_process_outcome.json')['primary']is True and io.read('results/E1079/v1/reading/return.json')['status']=='COMPLETE'
 assert io.read('results/E1079/report_artifact_manifest.json')['status']=='pass'
 a=io.read('results/E1078/v1/semantic_assessment.json');assert a['primary']is True and all(a['flags'].values())
 assert io.read('data/metadata/E1080_original_pattern_confirmation.json')['status']=='PASS_ORIGINAL_PATTERNS_UNCHANGED'
def freeze():
 q=io.read('data/metadata/E1080_qualification.json');assert q['status']=='PASS';io.guard('OP_E1080_qualification_v1')
 for name in [io.REG,'data/metadata/E1080_qualification.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 parent();assert not io.local(io.BASE+'/run').exists()and not io.local(io.BASE+'/analysis_config.json').exists();paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1080_qualification.json'}|set(q['bindings'])
 for folder,pattern in [('tools','*E1080*'),('data/metadata','E1080*'),('experiments','E1080*'),('results/E1080','*'),('logs/storage_resume_2026_10_03','OP_E1080*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
 paths-={'logs/storage_resume_2026_10_03/OP_E1080_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1080_freeze_v1_guard.json'};paths.update(['tools/E1079_projection_A.py','tools/E1079_projection_B.py','tools/E1074_partial_preservation.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1080_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_retained_manifest_parses=0,new_source_requests=0));print('E1080 qualified whole-label/painting-profile/source/code/runtime frozen before actual retained manifest parse.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();parent();io.guard('OP_E1080_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1080 committed retained-field release verified; no source request.')
def actual():
 from tools.E1080_driver import run
 io.verify();parent();g=io.guard('OP_E1080_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['creator_pid']==g['worker_pid']and permit['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];s=io.read(io.SPEC);io.write(io.BASE+'/analysis_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),once=True,no_new_source_request=True));io.write(io.BASE+'/analysis_config.json',{k:s[k]for k in ['source','source_bytes','source_SHA256']});a=run(io.BASE+'/analysis_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/analysis_intent.json']});a.update(new_source_requests=0,new_source_prose_views=0,parent_E1078_and_E1079_unchanged=True);io.verify();parent();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1080 retained manifest mapping witnesses ended; old source result unchanged, no network.')
def prepare():
 io.verify();parent();io.guard('OP_E1080_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['source_identity_after']and a['all_owned_children_ended']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1080 bounded parsed-URI metadata summary prepared; no source prose reprint.')
def record():
 io.verify();parent();io.guard('OP_E1080_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap'] and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1080 whole original parsed-metadata result received once.')
