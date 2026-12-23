import sys,os,subprocess
from tools import E1063_io as io
def freeze():
 q=io.read('data/metadata/E1063_qualification.json');assert q['status']=='PASS';io.guard('OP_E1063_qualification_v2')
 for name in [io.REG,'data/metadata/E1063_qualification.json']:
  for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
 from tools.OP012_io import no_partial_backfill
 assert no_partial_backfill();s=io.read(io.SPEC)
 for p in [s['raw_root'],io.BASE+'/acquisition.json',io.BASE+'/analysis_config.json',io.BASE+'/run',io.BASE+'/request_intent.json']:assert not io.local(p).exists()
 paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1063_qualification.json'}|set(q['bindings'])
 for folder,pattern in [('tools','*E1063*'),('data/metadata','E1063*'),('experiments','E1063*'),('results/E1063','*'),('logs/storage_resume_2026_10_03','OP_E1063*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
 paths-={'logs/storage_resume_2026_10_03/OP_E1063_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1063_freeze_v1_guard.json'}
 paths.update(['tools/E1057_transport.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/OP012_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1063_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_source_requests=0));print('E1063 qualified transport/whitelist/input/context/code/runtime frozen; no request.')
def launch():
 from tools.E1011_git_batches import verify_committed
 io.verify();io.guard('OP_E1063_freeze_v1');f=io.read(io.FREEZE);assert io.runtime()==f['runtime_files'];verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1063 committed release verified; sole metadata request permitted.')
def actual():
 from tools.E1057_transport import acquire
 from tools.E1063_driver import run
 io.verify();g=io.guard('OP_E1063_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)and io.read(io.FREEZE)['runtime_files']==io.runtime();io.storage();s=io.read(io.SPEC);io.write(io.BASE+'/request_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),url=s['url'],request_ordinal=1,launch_permit_SHA256=io.sha(io.BASE+'/launch_permit.json')));meta,body=acquire(s);root=s['raw_root'];io.local(root).mkdir(exist_ok=False)
 if body is not None:
  path=root+'/retained_entity.bin';io.local(path).open('xb').write(body);meta['retained_body']=dict(path=path,SHA256=io.sha(path),bytes=len(body))
 io.write(io.BASE+'/acquisition.json',dict(utc=io.now(),**meta))
 if meta['body_status']=='COMPLETE':
  b=meta['retained_body'];io.write(io.BASE+'/analysis_config.json',dict(source=b['path'],source_bytes=b['bytes'],source_SHA256=b['SHA256']));a=run(io.BASE+'/analysis_config.json',io.BASE+'/run')
 else:a=dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status=meta['body_status'],primary=None,projection=None,complete_ledgers_identical=None,actors=[],bindings={},all_owned_children_ended=True,source_identity_after=True)
 a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/request_intent.json',io.BASE+'/acquisition.json']})
 if body is not None:a['bindings'][meta['retained_body']['path']]=meta['retained_body']['SHA256']
 a.update(network_source_requests=1,article_content_unread=True);io.verify();io.storage();io.write(io.BASE+'/independent_audit.json',a);print('E1063 sole metadata GET ended; bounded records private, no article or source-error prose display.')
def prepare():
 io.verify();io.guard('OP_E1063_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1063 complete bounded bibliographic metadata view prepared; no article prose.')
def record():
 io.verify();io.guard('OP_E1063_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=32768 and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1063 complete original metadata view return verified once.')
