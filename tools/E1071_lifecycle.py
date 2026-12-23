import sys,os,subprocess,json
from tools import E1071_io as io
def parent():
 s=io.read(io.SPEC);assert io.sha(s['capture'])==s['capture_SHA256']and io.local(s['capture']).stat().st_size==s['capture_bytes']<=s['capture_cap']
 assert io.sha(s['original_image'])==s['original_image_SHA256']and io.local(s['original_image']).stat().st_size==s['original_image_bytes']<=s['decoded_cap']
 stop=io.read('data/metadata/E1070_image_delivery_stop.json');assert stop['observer_image_emissions']==0 and stop['primary']is None and all(not io.local(p).exists()for p in stop['original_missing_paths'])
 assert io.read('data/metadata/E1069_process_outcome.json')['primary']is True
def freeze():
    q=io.read('data/metadata/E1071_qualification.json');assert q['status']=='PASS';io.guard('OP_E1071_qualification_v1')
    for name in [io.REG,'data/metadata/E1071_qualification.json']:
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
    parent();s=io.read(io.SPEC)
    for p in [s['memory_alias'],io.BASE+'/delivery_config.json',io.BASE+'/delivery_run',io.BASE+'/view/intent.json',io.BASE+'/observation.json',io.BASE+'/analysis_config.json',io.BASE+'/run']:assert not io.local(p).exists()
    paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1071_qualification.json'}|set(q['bindings'])
    for folder,pattern in [('tools','*E1071*'),('data/metadata','E1071*'),('experiments','E1071*'),('results/E1071','*'),('logs/storage_resume_2026_10_03','OP_E1071*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1071_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1071_freeze_v1_guard.json'};paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1071_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_source_pixel_views=0));print('E1071 source/one-view/record-gate/whole-return/runtime frozen before pixels.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1071_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1071 committed one-view release verified; no pixels yet.')
def delivery():
 from tools.E1071_driver import run
 io.verify();parent();g=io.guard('OP_E1071_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];s=io.read(io.SPEC)
 assert io.sha(s['memory_alias'])==s['capture_SHA256']and io.local(s['memory_alias']).stat().st_size==s['capture_bytes']
 io.write(io.BASE+'/delivery_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),once=True,opaque_input_SHA256=s['capture_SHA256'],new_source_tool_calls=0,pixel_emissions=0))
 io.write(io.BASE+'/delivery_config.json',dict(mode='DELIVERY',source=s['memory_alias'],source_bytes=s['capture_bytes'],source_SHA256=s['capture_SHA256']))
 a=run(io.BASE+'/delivery_config.json',io.BASE+'/delivery_run');io.write(io.BASE+'/delivery_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['complete_ledgers_identical']and a['all_owned_children_ended'];parent();print('E1071 both retained-return consumers agree on complete admitted JPEG identity;0pixels emitted.')
def prepare_view():
 io.verify();parent();io.guard('OP_E1071_delivery_v1');a=io.read(io.BASE+'/delivery_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['complete_ledgers_identical']and a['source_identity_after']and a['all_owned_children_ended'];s=io.read(io.SPEC)
 for p,h in a['bindings'].items():assert io.sha(p)==h,p
 m=a['projection']['summary'];assert m['decoded_SHA256']==s['original_image_SHA256']and m['decoded_bytes']==s['original_image_bytes']and m['whole_capture_SHA256']==s['capture_SHA256'];io.local(io.BASE+'/view').mkdir(exist_ok=False)
 io.write(io.BASE+'/view/intent.json',dict(utc=io.now(),creator_pid=os.getpid(),source_capture=s['memory_alias'],source_capture_SHA256=s['capture_SHA256'],delivery_audit_SHA256=io.sha(io.BASE+'/delivery_audit.json'),original_prefix=m['original_prefix'],presentation_prefix=m['presentation_prefix'],encoded_ASCII_SHA256=m['encoded_ASCII_SHA256'],source_JPEG_SHA256=m['decoded_SHA256'],dimensions=s['dimensions'],detail='original',first_human_emission_only=True,pixel_emissions_permitted=1,new_view_image_calls=0,new_source_requests=0));print('E1071 first-display prefix-only intent verified; exact bytes/base64 unchanged, no new source call.')
def record_view():
 io.verify();parent();io.guard('OP_E1071_view_prepare_v1');s=io.read(io.SPEC);i=io.read(io.BASE+'/view/intent.json');assert i['delivery_audit_SHA256']==io.sha(io.BASE+'/delivery_audit.json')and i['source_capture_SHA256']==io.sha(s['memory_alias'])==s['capture_SHA256'];p=io.BASE+'/observation.json';assert io.local(p).stat().st_size<=s['body_cap']
 from tools.E1070_projection_A import inspect as A
 from tools.E1070_projection_B import inspect as B
 raw=io.local(p).read_bytes();assert A(raw,s)==B(raw,s)
 io.write(io.BASE+'/view/return.json',dict(utc=io.now(),status='COMPLETE',complete_frame_observed=A(raw,s)['summary']['observation']['whole_frame_visible'],observer_count=1,source_capture_SHA256=s['capture_SHA256'],observation_SHA256=io.sha(p),new_view_image_calls=0,pixel_emissions=1,original_E1070_human_emissions_still_zero=True,independent_paleographic_verification=False));print('E1071 first image emission/one-observer record retained; no repeat/toolcall or E1070upgrade.')
def actual():
    from tools.E1071_driver import run
    io.verify();parent();io.guard('OP_E1071_view_return_v1');s=io.read(io.SPEC);v=io.read(io.BASE+'/view/return.json');assert v['status']=='COMPLETE'and v['observation_SHA256']==io.sha(io.BASE+'/observation.json')
    source=io.BASE+'/observation.json';io.write(io.BASE+'/analysis_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),once=True,observation_SHA256=io.sha(source),source_image_views=1,new_source_requests=0));io.write(io.BASE+'/analysis_config.json',dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));a=run(io.BASE+'/analysis_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/analysis_intent.json',io.BASE+'/view/intent.json',io.BASE+'/view/return.json',io.BASE+'/delivery_audit.json',io.BASE+'/delivery_config.json',io.BASE+'/delivery_intent.json',s['memory_alias']]});a.update(new_source_requests=0,source_image_views=1,physical_observer_count=1,independent_paleographic_verification=False);io.verify();parent();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1071 complete observation-record/gate witnesses ended; no independent pixel reading claimed.')
def prepare():
    io.verify();parent();io.guard('OP_E1071_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['source_identity_after']and a['all_owned_children_ended']
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1071 bounded whole observation/gate summary prepared; image not reprinted.')
def record():
    io.verify();parent();io.guard('OP_E1071_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1071 complete original observation/gate metadata return received once.')
