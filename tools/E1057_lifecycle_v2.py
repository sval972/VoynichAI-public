import os,sys,subprocess
from tools import E1057_io_v2 as io

def freeze():
 q=io.read('data/metadata/E1057_qualification_v2.json');assert q['status']=='PASS';io.guard('OP_E1057_qualification_v2')
 for name in [io.REG,'data/metadata/E1057_qualification_v2.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 io.storage();paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1057_qualification_v2.json'}|set(q['bindings'])
 for folder,pattern in [('tools','*E1057*'),('data/metadata','E1057*'),('experiments','E1057*'),('results/E1057','*'),('logs/storage_resume_2026_10_03','OP_E1057*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file())
 paths={p for p in paths if p not in ['logs/storage_resume_2026_10_03/OP_E1057_freeze_v2.log','logs/storage_resume_2026_10_03/OP_E1057_freeze_v2_guard.json']}
 paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1047_lifecycle.py','tools/E1053_partial_preservation.py','tools/E1053_io.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/project_stream_hash_OP.py','tools/run_with_storage_base_guard_v6_tree.py'])
 io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,network_source_requests=0,source_views=0,completed_freeze_guard_tag='OP_E1057_freeze_v2'));print('E1057 qualified transport/XML/code/input/runtime frozen before request.')

def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1057_freeze_v2');f=io.read(io.FREEZE);assert io.runtime()==f['runtime_files'];verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1057 local release verified; one fixed metadata request permitted.')

def actual():
 from tools.E1057_transport import acquire
 from tools.E1057_driver_v2 import run
 io.verify();gate=io.guard('OP_E1057_launch_gate_v1');permit=io.read(io.BASE+'/launch_permit.json');assert permit['creator_pid']==gate['worker_pid']and permit['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];io.storage();s=io.read(io.SPEC)
 io.write(io.BASE+'/request_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),url=s['url'],request_ordinal=1,launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json')))
 meta,body=acquire(s);root=s['raw_root'];io.local(root).mkdir(exist_ok=False)
 if body is not None:
  path=root+'/retained_entity.bin';io.local(path).open('xb').write(body);meta['retained_body']=dict(path=path,SHA256=io.sha(path),bytes=len(body))
 io.write(io.BASE+'/acquisition.json',dict(utc=io.now(),**meta))
 if meta['body_status']=='COMPLETE':
  b=meta['retained_body'];io.write(io.BASE+'/analysis_config.json',dict(source=b['path'],source_bytes=b['bytes'],source_SHA256=b['SHA256']));a=run(io.BASE+'/analysis_config.json',io.BASE+'/run')
 else:a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status=meta['body_status'],primary=None,projection=None,complete_ledgers_identical=None,actors=[],bindings={},all_owned_children_ended=True,source_identity_after=True)
 a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/request_intent.json',io.BASE+'/acquisition.json']})
 if body is not None:a['bindings'][meta['retained_body']['path']]=meta['retained_body']['SHA256']
 a['network_source_requests']=1;a['source_body_human_views']=0;a['PDF_byte_correspondence']='NOT_VERIFIED';io.verify();io.storage();io.write(io.BASE+'/independent_audit.json',a);print('E1057 sole request ended; private metadata witnesses retained, no source prose displayed.')

def prepare():
 io.verify();io.guard('OP_E1057_actual_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1057 single bounded status/date aggregate prepared; no source prose.')

def record():
 io.verify();io.guard('OP_E1057_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=2048 and io.sha(i['path'])==i['SHA256'];assert io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',intent_SHA256=io.sha(root+'/intent.json'),original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1057 complete exact once-only metadata aggregate receipt verified.')
