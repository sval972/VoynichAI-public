import os,sys,subprocess,json
from tools import E1082_io as io
def parent():
    assert io.read('data/metadata/E1081_process_outcome.json')['primary']is True and io.read('results/E1081/v1/reading/return.json')['status']=='COMPLETE'and io.read('results/E1081/report_artifact_manifest.json')['status']=='pass'
    for t in io.read(io.SPEC)['targets']:assert io.sha(t['original_image'])==t['original_image_SHA256']and io.local(t['original_image']).stat().st_size==t['original_image_bytes']<=t['decoded_cap']
def freeze():
    parent();names=[io.REG,'data/metadata/E1082_delivery_qualification_v3.json','data/metadata/E1082_observation_qualification_v2.json'];paths=set(names)
    io.guard('OP_E1082_delivery_qualification_v3');io.guard('OP_E1082_observation_qualification_v2');io.guard('OP_E1082_lifecycle_qualification_v1')
    names.append('data/metadata/E1082_lifecycle_qualification.json')
    for name in names:
        assert io.read(name).get('status','PASS')=='PASS'
        for p,h in io.read(name)['bindings'].items():assert io.sha(p)==h,p;paths.add(p)
    paths.update(names)
    for t in io.read(io.SPEC)['targets']:assert not io.local(t['memory_image_alias']).exists()and not io.local(t['capture']).exists()
    for p in ['/launch_permit.json','/view/pair_intent.json','/observation.json','/analysis_config.json','/run']:assert not io.local(io.BASE+p).exists()
    for folder,pattern in [('tools','*E1082*'),('data/metadata','E1082*'),('experiments','E1082*'),('results/E1082','*'),('logs/storage_resume_2026_10_03','OP_E1082*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1082_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1082_freeze_v1_guard.json'}
    paths.update(['tools/E1071_delivery_A.py','tools/E1071_delivery_B.py','tools/E934_reference.py','tools/E1081_io.py','tools/E1069_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/OP012_io.py','tools/E1074_partial_preservation.py','tools/E1047_lifecycle.py','tools/E1039_lifecycle.py','tools/E1011_git_batches.py','tools/E1010_process_tree_v2.py','tools/run_with_storage_base_guard_v6_tree.py','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv']);io.storage();io.write(io.FREEZE,dict(utc=io.now(),completed_freeze_guard_tag='OP_E1082_freeze_v1',bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=io.runtime(),runtime_version=sys.version,source_view_image_calls=0,human_pixel_emissions=0));print('E1082 qualified fixed-pair delivery/record/combined path/input/runtime frozen before source calls or pixels.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1082_freeze_v1');f=io.read(io.FREEZE);assert f['runtime_files']==io.runtime();verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),release_commit=commit,freeze_SHA256=io.sha(io.FREEZE)));print('E1082 committed first-pair view release verified; zero source-image calls/pixels.')
def prepare_images():
    io.verify();parent();g=io.guard('OP_E1082_launch_gate_v1');p=io.read(io.BASE+'/launch_permit.json');assert p['creator_pid']==g['worker_pid']and p['freeze_SHA256']==io.sha(io.FREEZE)and io.runtime()==io.read(io.FREEZE)['runtime_files'];s=io.read(io.SPEC);io.local(io.BASE+'/view').mkdir(exist_ok=False);io.local(io.BASE+'/captures').mkdir(exist_ok=False)
    plans=[]
    for t in s['targets']:
        assert not io.local(t['capture']).exists();raw=io.local(t['original_image']).read_bytes();io.local(t['memory_image_alias']).open('xb').write(raw);assert io.sha(t['memory_image_alias'])==t['original_image_SHA256'];plans.append(dict(role=t['role'],tool='view_image',args=dict(path=t['original_call_path'],detail='original'),capture=t['capture']))
    io.write(io.BASE+'/source_view_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),calls=plans,call_budget=2,pixel_emissions=0,complete_original_envelopes_saved_before_delivery_or_emission=True));print('E1082 two exact byte aliases/source-call intents prepared; zero actual calls/pixels.')
def delivery():
    from tools.E1082_driver import run
    io.verify();parent();io.guard('OP_E1082_image_prepare_v1');s=io.read(io.SPEC);plans=io.read(io.BASE+'/source_view_intent.json')['calls'];results={}
    for t,plan in zip(s['targets'],plans):
        role=t['role'];source=t['capture'];assert plan['role']==role and io.local(source).stat().st_size<=s['capture_cap'];original=io.read(source);assert original['tool']==plan['tool']and original['args']==plan['args']
        config=io.BASE+'/delivery_'+role+'.json';io.write(config,dict(mode='DELIVERY',target_role=role,source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));audit=run(config,io.BASE+'/delivery_run/'+role);io.write(io.BASE+'/delivery_audit_'+role+'.json',audit);assert audit['P0']=='PASS_SCOPED_PROVENANCE'and audit['primary']is True and audit['complete_ledgers_identical']and audit['all_owned_children_ended'];results[role]=audit
    io.write(io.BASE+'/delivery_pair_complete.json',dict(utc=io.now(),source_tool_calls=2,human_pixel_emissions=0,all_workers_ended=True,audit_bindings={r:io.sha(io.BASE+'/delivery_audit_'+r+'.json')for r in results}));print('E1082 both whole original envelopes/exact-byte consumers passed before any pixels.')
def prepare_pair_view():
    io.verify();parent();io.guard('OP_E1082_delivery_v1');s=io.read(io.SPEC);entries=[]
    for t in s['targets']:
        a=io.read(io.BASE+'/delivery_audit_'+t['role']+'.json');assert a['primary']is True and a['complete_ledgers_identical']and a['source_identity_after']and a['all_owned_children_ended']
        for p,h in a['bindings'].items():assert io.sha(p)==h,p
        m=a['projection']['summary'];entries.append(dict(role=t['role'],source_SHA256=t['original_image_SHA256'],source_bytes=t['original_image_bytes'],capture_SHA256=io.sha(t['capture']),encoded_ASCII_SHA256=m['encoded_ASCII_SHA256'],original_prefix=m['original_prefix'],presentation_prefix=m['presentation_prefix'],detail='original',dimensions=t['dimensions']))
    io.write(io.BASE+'/view/pair_intent.json',dict(utc=io.now(),targets=entries,once_each_in_order=True,source_tool_calls=2,consumer_source_tool_calls=0,pixel_emissions_per_image_permitted=1,word_correspondence_established=False));print('E1082 both validated original captures ready for one paired prefix-only first emission; zero pixels yet.')
def record_view():
    from tools.E1082_projection_A import inspect as A
    from tools.E1082_projection_B import inspect as B
    io.verify();parent();io.guard('OP_E1082_pair_view_prepare_v1');s=io.read(io.SPEC);p=io.BASE+'/observation.json';raw=io.local(p).read_bytes();assert len(raw)<=s['body_cap']and A(raw,s)==B(raw,s)
    io.write(io.BASE+'/view/return.json',dict(utc=io.now(),status='COMPLETE',pixel_emissions=2,observer_count=1,independent_paleographic_verification=False,observation_SHA256=io.sha(p),pair_view_intent_SHA256=io.sha(io.BASE+'/view/pair_intent.json'),pair_emission_once=True,source_tool_calls=2,whole_frames_visible=[v['whole_frame_visible']for v in A(raw,s)['summary']['observation']['leaves']]));print('E1082 single paired first emission/one-observer complete record retained; no independent physical corroboration claimed.')
def actual():
    from tools.E1082_driver import run
    from tools.E1082_combined_path import validate,save_final
    io.verify();parent();io.guard('OP_E1082_view_return_v1');s=io.read(io.SPEC);source=io.BASE+'/observation.json';io.write(io.BASE+'/analysis_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),once=True,observation_SHA256=io.sha(source),source_view_image_calls=2,human_pixel_emissions=2));config=io.BASE+'/analysis_config.json';io.write(config,dict(mode='OBSERVATION',source=source,source_bytes=io.local(source).stat().st_size,source_SHA256=io.sha(source)));a=run(config,io.BASE+'/run')
    deliveries={t['role']:io.read(io.BASE+'/delivery_audit_'+t['role']+'.json')for t in s['targets']};intentpath=io.BASE+'/view/pair_intent.json';receipt=io.read(io.BASE+'/view/return.json');assert validate(s,deliveries,dict(path=intentpath,value=io.read(intentpath)),receipt,source,a)
    a['bindings'].update(io.read(io.FREEZE)['bindings'])
    paths=[io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/source_view_intent.json',intentpath,io.BASE+'/view/return.json',io.BASE+'/delivery_pair_complete.json',io.BASE+'/analysis_intent.json']
    for t in s['targets']:
        paths.extend([t['capture'],t['memory_image_alias'],io.BASE+'/delivery_audit_'+t['role']+'.json',io.BASE+'/delivery_'+t['role']+'.json']);a['bindings'].update(deliveries[t['role']]['bindings'])
    a['bindings'].update({p:io.sha(p)for p in paths});a.update(source_view_image_calls=2,human_pixel_emissions=2,observer_count=1,independent_paleographic_verification=False,word_correspondence_established=False,new_network_requests=0,combined_path_verified=True);io.verify();parent();io.storage();save_final(io.BASE+'/independent_audit.json',a);assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended'];print('E1082 complete paired observation record/independent gates and qualified combined final path ended.')
def prepare():
    io.verify();parent();io.guard('OP_E1082_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['combined_path_verified']
    for p,h in a['bindings'].items():assert io.sha(p)==h,p
    raw=io.render(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1082 whole one-observer pair record/gate summary prepared; no source image reprint.')
def record():
    io.verify();parent();io.guard('OP_E1082_reading_prepare_v1');root=io.BASE+'/reading';v=io.read(root+'/intent.json');raw=io.local(v['path']).read_bytes();assert len(raw)==v['bytes']<=io.read(io.SPEC)['view_cap']and io.sha(v['path'])==v['SHA256']and io.exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1082 whole original one-observer pair record/gate metadata received once.')
