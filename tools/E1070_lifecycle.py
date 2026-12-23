import sys,os,subprocess,json
from tools import E1070_io as io
def parent():
    s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']<=2097152
    assert io.read('data/metadata/E1069_process_outcome.json')['primary']is True and io.read('results/E1069/v1/reading/return.json')['status']=='COMPLETE'
def freeze():
    q=io.read('data/metadata/E1070_qualification.json');assert q['status']=='PASS';io.guard('OP_E1070_qualification_v1')
    for name in [io.REG,'data/metadata/E1070_qualification.json']:
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p
    parent();s=io.read(io.SPEC)
    for p in [s['alias'],io.BASE+'/view/intent.json',io.BASE+'/observation.json',io.BASE+'/analysis_config.json',io.BASE+'/run']:assert not io.local(p).exists()
    paths=set(io.read(io.REG)['bindings'])|{io.REG,'data/metadata/E1070_qualification.json'}|set(q['bindings'])
    for folder,pattern in [('tools','*E1070*'),('data/metadata','E1070*'),('experiments','E1070*'),('results/E1070','*'),('logs/storage_resume_2026_10_03','OP_E1070*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1070_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1070_freeze_v1_guard.json'};paths.update(['tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1070_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,actual_source_pixel_views=0));print('E1070 source/one-view/record-gate/whole-return/runtime frozen before pixels.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1070_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1070 committed one-view release verified; no pixels yet.')
def prepare_view():
    io.verify();parent();g=io.guard('OP_E1070_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];s=io.read(io.SPEC);io.local(io.BASE+'/view').mkdir(exist_ok=False)
    with io.local(s['source']).open('rb')as src,io.local(s['alias']).open('xb')as dest:
        data=src.read(2097153);assert len(data)==s['source_bytes']<=2097152;assert dest.write(data)==len(data);dest.flush()
    assert io.sha(s['alias'])==s['source_SHA256'];io.write(io.BASE+'/view/intent.json',dict(utc=io.now(),creator_pid=os.getpid(),path=s['alias'],absolute_path=str(io.local(s['alias'])),SHA256=io.sha(s['alias']),dimensions=s['dimensions'],detail='original',once=True,source_image_views_permitted=1,new_source_requests=0));print('E1070 byte-identical JPEG alias/one-view intent prepared; pixels unopened.')
def validate_view():
    from tools.E1070_view import validate
    io.verify();parent();io.guard('OP_E1070_view_prepare_v1');s=io.read(io.SPEC);root=io.BASE+'/view';i=io.read(root+'/intent.json');assert i['path']==s['alias']and i['SHA256']==io.sha(s['alias'])==s['source_SHA256']and i['detail']=='original'
    original=root+'/original_tool_return.json';assert io.local(original).stat().st_size<=s['original_view_json_cap'];capture=io.read(original);value=validate(capture,s,io.R);io.write(root+'/validated_return.json',dict(utc=io.now(),**value,original_tool_return_SHA256=io.sha(original),intent_SHA256=io.sha(root+'/intent.json')));print('E1070 exact complete image-tool return preserved/equivalence checked before pixel emission.')
def record_view():
    io.verify();parent();io.guard('OP_E1070_view_validation_v1');s=io.read(io.SPEC);v=io.read(io.BASE+'/view/validated_return.json');assert v['status']=='MECHANICALLY_VALIDATED_BEFORE_PIXEL_EMISSION'and v['original_tool_return_SHA256']==io.sha(io.BASE+'/view/original_tool_return.json');p=io.BASE+'/observation.json';assert io.local(p).stat().st_size<=s['body_cap']
    from tools.E1070_projection_A import inspect as A
    from tools.E1070_projection_B import inspect as B
    raw=io.local(p).read_bytes();assert A(raw,s)==B(raw,s)
    io.write(io.BASE+'/view/return.json',dict(utc=io.now(),status='COMPLETE',whole_original_image_tool_result_preserved=True,complete_frame_observed=A(raw,s)['summary']['observation']['whole_frame_visible'],observer_count=1,original_tool_return_SHA256=v['original_tool_return_SHA256'],observation_SHA256=io.sha(p),image_view_invocations=1,pixel_emissions=1,independent_paleographic_verification=False));print('E1070 single original image view/one-observer record retained; no repeat.')
def actual():
    from tools.E1070_driver import run
    io.verify();parent();io.guard('OP_E1070_view_return_v1');s=io.read(io.SPEC);v=io.read(io.BASE+'/view/return.json');assert v['status']=='COMPLETE'and v['observation_SHA256']==io.sha(io.BASE+'/observation.json')
    source=io.BASE+'/observation.json';io.write(io.BASE+'/analysis_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),once=True,observation_SHA256=io.sha(source),source_image_views=1,new_source_requests=0));io.write(io.BASE+'/analysis_config.json',dict(source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));a=run(io.BASE+'/analysis_config.json',io.BASE+'/run');a['bindings'].update(io.read(io.FREEZE)['bindings']);a['bindings'].update({p:io.sha(p)for p in [io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/analysis_intent.json',io.BASE+'/view/intent.json',io.BASE+'/view/original_tool_return.json',io.BASE+'/view/validated_return.json',io.BASE+'/view/return.json',s['alias']]});a.update(new_source_requests=0,source_image_views=1,physical_observer_count=1,independent_paleographic_verification=False);io.verify();parent();io.storage();io.write(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1070 complete observation-record/gate witnesses ended; no independent pixel reading claimed.')
def prepare():
    io.verify();parent();io.guard('OP_E1070_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['source_identity_after']and a['all_owned_children_ended']
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1070 bounded whole observation/gate summary prepared; image not reprinted.')
def record():
    io.verify();parent();io.guard('OP_E1070_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(i['path'])==i['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1070 complete original observation/gate metadata return received once.')
