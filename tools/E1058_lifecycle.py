import os,sys,subprocess
from tools import E1058_io as io

def freeze():
 q=io.read('data/metadata/E1058_qualification.json');assert q['status']=='PASS';io.guard('OP_E1058_qualification_v1')
 for name in [io.REG,'data/metadata/E1058_qualification.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 s=io.read(io.SPEC);cfg=dict(sources=[dict(path=p,bytes=io.local(p).stat().st_size,SHA256=io.sha(p))for p in s['sources']],split=dict(path=s['split'],bytes=io.local(s['split']).stat().st_size,SHA256=io.sha(s['split'])));io.validate(cfg,False);io.write(io.BASE+'/actual_config.json',cfg);io.storage();paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1058_qualification.json'}|set(q['bindings'])
 for folder,pattern in [('tools','*E1058*'),('data/metadata','E1058*'),('experiments','E1058*'),('results/E1058','*'),('logs/storage_resume_2026_10_03','OP_E1058*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file())
 paths-={'logs/storage_resume_2026_10_03/OP_E1058_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1058_freeze_v1_guard.json'};paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1047_lifecycle.py','tools/E1054_io.py','tools/E1053_partial_preservation.py','tools/E1053_io.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v6_tree.py']);io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,role=s['role'],new_source_analysis_started=False,completed_freeze_guard_tag='OP_E1058_freeze_v1'));print('E1058 qualified exact metadata code/input/runtime frozen; own live freeze files excluded.')

def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1058_freeze_v1');f=io.read(io.FREEZE);assert io.runtime()==f['runtime_files'];verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1058 committed release verified; fixed saved TRAIN metadata analysis permitted.')

def actual():
 from tools.E1058_driver import run
 io.verify();gate=io.guard('OP_E1058_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['creator_pid']==gate['worker_pid']and permit['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];io.storage();io.write(io.BASE+'/analysis_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json'),analysis_ordinal=1));a=run(io.BASE+'/actual_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/analysis_intent.json']});io.verify();io.storage();io.write(io.BASE+'/independent_audit.json',a);print('E1058 fixed metadata actors ended; complete private algebra ledgers retained, no text model.')

def prepare():
 io.verify();io.guard('OP_E1058_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1058 once-only rank/count metadata aggregate prepared; no source rows displayed.')

def record():
 io.verify();io.guard('OP_E1058_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=2048 and io.sha(i['path'])==i['SHA256'];assert io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1058 exact complete original metadata aggregate receipt verified.')
