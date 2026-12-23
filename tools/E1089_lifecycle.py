import os,subprocess,ast,json
from tools import E1089_io as io
from tools.E1089_driver import run,typed
def parent():
    assert io.prior.preserved();s=io.read(io.SPEC);assert io.sha(s['source'])==s['source_SHA256']and io.local(s['source']).stat().st_size==s['source_bytes']
    p='data/metadata/E1088_process_outcome.json';m=io.read('results/E1088/report_artifact_manifest.json');assert io.sha(p)==m['hashes'][p]and io.read(p)['primary']is False and io.read('results/E1088/v1/reading/return.json')['status']=='COMPLETE'
def freeze():
    parent();names=['data/metadata/E1089_engine_qualification_v2.json','data/metadata/E1089_delivery_observation_qualification.json','data/metadata/E1089_combined_path_qualification.json'];tags=['OP_E1089_engine_qualification_v2','OP_E1089_delivery_observation_qualification_v1','OP_E1089_combined_path_qualification_v1']
    for name,tag in zip(names,tags):assert io.read(name)['status']=='PASS'and io.verify_map(io.read(name)['bindings']);io.guard(tag)
    io.verify(io.OWNED_MANIFEST);pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings']);pins.update(io.read(io.REG)['bindings']);paths=set(pins)|{io.REG}
    for folder,pattern in [('tools','*E1089*'),('data/metadata','E1089*'),('experiments','E1089*'),('results/E1089','*'),('logs/storage_resume_2026_10_03','OP_E1089*')]:paths.update(p.relative_to(io.R).as_posix()for p in(io.R/folder).rglob(pattern)if p.is_file()and p.suffix not in ['.pyc','.pyo'])
    paths-={'logs/storage_resume_2026_10_03/OP_E1089_freeze_v1.log','logs/storage_resume_2026_10_03/OP_E1089_freeze_v1_guard.json'};paths.update(['tools/E1086_partial_preservation.py','tools/E1074_partial_preservation.py','tools/OP012_io.py','tools/E896_common.py','tools/E844_io.py','tools/E843_io.py','tools/E1010_process_tree_v2.py','tools/E1011_git_batches.py','tools/run_with_storage_base_guard_v6_tree.py','data/metadata/E936_view_helpers.js.txt','.gitattributes','logs/git_lfs_migration_20261016/all-unpushed-commits.csv'])
    for p in ['font_audit.json','font_gate_decision.json','raster_audit.json','rasters','captures','source_view_intent.json','view','observation.json','independent_audit.json','reading','launch_permit.json']:assert not io.local(io.BASE+'/'+p).exists()
    for p in paths:
        if p.endswith('.py'):ast.parse(io.local(p).read_text())
    records={v['path']:v['sha256']for v in io.read('data/metadata/E1087_code_freeze.json')['runtime_files']+io.extra_runtime()};io.storage();io.write(io.FREEZE,dict(utc=io.now(),bindings={p:io.sha(p)for p in sorted(paths)},runtime_files=[dict(path=p,sha256=h)for p,h in sorted(records.items())],renderer_runtime_files=io.extra_runtime(),source_font_render_or_view_APIs=0));print('E1089 qualified conditional font/render/pair/record paths and complete runtime footprints frozen; no source render or pixels.')
def launch():
    from tools.E1011_git_batches import verify_committed
    io.verify();parent();io.guard('OP_E1089_freeze_v1');f=io.read(io.FREEZE);verify_committed(sorted(set(f['bindings'])|{io.FREEZE}));commit=subprocess.run(['git','rev-parse','HEAD'],cwd=io.R,capture_output=True,check=True).stdout.decode().strip();io.write(io.BASE+'/launch_permit.json',dict(utc=io.now(),creator_pid=os.getpid(),freeze_SHA256=io.sha(io.FREEZE),release_commit=commit));print('E1089 committed conditional paired-render release verified; no source font inspection or pixels.')
def permit():
    io.verify();parent();g=io.guard('OP_E1089_launch_gate_v1');v=io.read(io.BASE+'/launch_permit.json');assert v['creator_pid']==g['worker_pid']and v['freeze_SHA256']==io.sha(io.FREEZE)
def check_audit(a):
    assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and a['source_identity_after']and io.verify_map(a['bindings']);return True
def font_gate():
    permit();s=io.read(io.SPEC);config=io.BASE+'/font_config.json';io.write(config,{k:s[k]for k in ['source','source_bytes','source_SHA256']});a=run('FONT',config,io.BASE+'/font_run');io.write(io.BASE+'/font_audit.json',a);assert check_audit(a);io.write(io.BASE+'/font_gate_decision.json',dict(utc=io.now(),creator_pid=os.getpid(),primary=a['primary'],font_audit_SHA256=io.sha(io.BASE+'/font_audit.json'),source_SHA256=s['source_SHA256']));print('E1089 complete source font/viewport metadata gate retained; zero source rasters/calls/pixels.')
def font_ready():
    g=io.guard('OP_E1089_font_gate_v1');d=io.read(io.BASE+'/font_gate_decision.json');a=io.read(io.BASE+'/font_audit.json');assert d['creator_pid']==g['worker_pid']and d['font_audit_SHA256']==io.sha(io.BASE+'/font_audit.json')and d['source_SHA256']==io.read(io.SPEC)['source_SHA256']and d['primary']is a['primary']and check_audit(a);return a['primary']is True
def raster():
    permit();assert font_ready();s=io.read(io.SPEC);config=io.BASE+'/raster_config.json';io.write(config,dict(**{k:s[k]for k in ['source','source_bytes','source_SHA256']},output_root=io.BASE+'/rasters'));a=run('RASTER',config,io.BASE+'/raster_run');io.write(io.BASE+'/raster_audit.json',a);assert check_audit(a);print('E1089 two fixed120dpi full-source-viewport renderer outcomes retained; zero image calls or pixels.')
def prepare_images():
    permit();assert font_ready();io.guard('OP_E1089_raster_v1');a=io.read(io.BASE+'/raster_audit.json');assert check_audit(a)and a['primary']is True;targets=[];io.local(io.BASE+'/captures').mkdir(exist_ok=False);io.local(io.BASE+'/view').mkdir(exist_ok=False)
    for role,p in zip(io.read(io.SPEC)['roles'],a['projection']):
        assert p['renderer']==role and io.sha(p['path'])==p['SHA256'];target=dict(role=role,path=p['path'],call_path=str(io.local(p['path'])),bytes=p['bytes'],SHA256=p['SHA256'],dimensions=p['dimensions']);targets.append(dict(target=target,tool='view_image',args=dict(path=target['call_path'],detail='original'),capture=io.BASE+'/captures/'+role+'.json'))
    io.write(io.BASE+'/source_view_intent.json',dict(utc=io.now(),creator_pid=os.getpid(),targets=targets,call_budget=2,complete_originals_saved_before_validation_or_pixels=True));print('E1089 both fixed PNG source-call intents ready; zero source image calls or emissions.')
def delivery():
    permit();io.guard('OP_E1089_image_prepare_v1');intent=io.read(io.BASE+'/source_view_intent.json');audits={}
    assert all(io.local(t['capture']).is_file()for t in intent['targets'])
    for t in intent['targets']:
        target=t['target'];role=target['role'];config=io.BASE+'/delivery_'+role+'_config.json';io.write(config,dict(source=t['capture'],source_bytes=io.local(t['capture']).stat().st_size,source_SHA256=io.sha(t['capture']),target=target));a=run('DELIVERY',config,io.BASE+'/delivery_'+role+'_run');io.write(io.BASE+'/delivery_'+role+'_audit.json',a);assert check_audit(a);audits[role]=a
    io.write(io.BASE+'/delivery_pair_decision.json',dict(utc=io.now(),ready=all(a['primary']is True and a['complete_contracts_identical']is True for a in audits.values()),source_original_captures=2,human_pixel_emissions=0,audit_bindings={role:io.sha(io.BASE+'/delivery_'+role+'_audit.json')for role in audits}));print('E1089 both complete original capture consumers ended; zero human pixels.')
def prepare_pair():
    permit();io.guard('OP_E1089_delivery_v1');d=io.read(io.BASE+'/delivery_pair_decision.json');assert d['ready']is True;targets=[]
    for t in io.read(io.BASE+'/source_view_intent.json')['targets']:
        role=t['target']['role'];a=io.read(io.BASE+'/delivery_'+role+'_audit.json');assert check_audit(a)and a['primary']is True and d['audit_bindings'][role]==io.sha(io.BASE+'/delivery_'+role+'_audit.json');m=a['projection'];targets.append(dict(role=role,expected={k:t['target'][k]for k in ['path','bytes','SHA256','dimensions']},call_path=t['target']['call_path'],capture=t['capture'],capture_SHA256=io.sha(t['capture']),encoded_ASCII_SHA256=m['encoded_ASCII_SHA256'],original_prefix=m['original_prefix'],presentation_prefix='data:image/png;base64,',detail='original'))
    io.write(io.BASE+'/view/pair_intent.json',dict(utc=io.now(),targets=targets,once_each_in_order=True,source_image_calls=2,pixel_emissions_per_image_permitted=1));print('E1089 BOTH exact-PNG captures ready for prefix-only paired first emission; zero pixels yet.')
def observation_targets():return [dict(role=t['role'],dimensions=t['expected']['dimensions'])for t in io.read(io.BASE+'/view/pair_intent.json')['targets']]
def record_view():
    permit();io.guard('OP_E1089_pair_prepare_v1');s=io.read(io.SPEC);targets=observation_targets();raw=io.local(io.BASE+'/observation.json').read_bytes();from tools.E1089_observation_A import inspect as A
    from tools.E1089_observation_B import inspect as B
    left=A(raw,s,targets);assert typed(left)==typed(B(raw,s,targets))and all(v['whole_frame_visible']for v in left['observation']['frames']);io.write(io.BASE+'/view/return.json',dict(utc=io.now(),status='COMPLETE',pixel_emissions=2,observer_count=1,independent_physical_verification=False,pair_emission_once=True,observation_SHA256=io.sha(io.BASE+'/observation.json'),pair_intent_SHA256=io.sha(io.BASE+'/view/pair_intent.json')));print('E1089 once-paired first emission and complete one-observer uncertainty record verified; no independent physical review claim.')
def final():
    permit();f=io.read(io.FREEZE);font=io.read(io.BASE+'/font_audit.json');assert check_audit(font);paths=[io.FREEZE,io.BASE+'/launch_permit.json',io.BASE+'/font_audit.json',io.BASE+'/font_gate_decision.json'];bindings=dict(f['bindings']);bindings.update(font['bindings']);stages=dict(font=font['primary'],raster=None,delivery=None,observation=None);projection=None;sourcecalls=0;emissions=0;missing=[]
    if font_ready():
        io.guard('OP_E1089_raster_v1');r=io.read(io.BASE+'/raster_audit.json');assert check_audit(r);bindings.update(r['bindings']);paths.append(io.BASE+'/raster_audit.json');stages['raster']=r['primary']
        if r['primary']is True:
            io.guard('OP_E1089_delivery_v1');d=io.read(io.BASE+'/delivery_pair_decision.json');paths += [io.BASE+'/source_view_intent.json',io.BASE+'/delivery_pair_decision.json'];sourcecalls=2;stages['delivery']=d['ready']
            for role in io.read(io.SPEC)['roles']:
                a=io.read(io.BASE+'/delivery_'+role+'_audit.json');assert check_audit(a);bindings.update(a['bindings']);paths += [io.BASE+'/delivery_'+role+'_audit.json',io.BASE+'/captures/'+role+'.json']
            if d['ready']is True:
                io.guard('OP_E1089_view_return_v1');receipt=io.read(io.BASE+'/view/return.json');assert receipt['status']=='COMPLETE'and receipt['pixel_emissions']==2 and receipt['pair_emission_once']is True and receipt['observation_SHA256']==io.sha(io.BASE+'/observation.json')and receipt['pair_intent_SHA256']==io.sha(io.BASE+'/view/pair_intent.json');config=io.BASE+'/observation_config.json';io.write(config,dict(source=io.BASE+'/observation.json',source_bytes=io.local(io.BASE+'/observation.json').stat().st_size,source_SHA256=io.sha(io.BASE+'/observation.json'),targets=observation_targets()));o=run('OBSERVATION',config,io.BASE+'/observation_run');assert check_audit(o)
                from tools.E1089_pair_links import validate
                deliveries={role:io.read(io.BASE+'/delivery_'+role+'_audit.json')for role in io.read(io.SPEC)['roles']};assert validate(io.read(io.SPEC),r,deliveries,io.read(io.BASE+'/view/pair_intent.json'),receipt,io.BASE+'/observation.json',o,io.BASE+'/view/pair_intent.json');bindings.update(o['bindings']);projection=o['projection'];stages['observation']=o['primary'];emissions=2;paths += [io.BASE+'/view/pair_intent.json',io.BASE+'/view/return.json']
    if emissions==0:
        missing=[io.BASE+'/view/pair_intent.json',io.BASE+'/view/return.json',io.BASE+'/observation.json',io.BASE+'/observation_config.json',io.BASE+'/observation_run'];assert all(not io.local(p).exists()for p in missing)
        if not stages['font']:missing += [io.BASE+'/rasters',io.BASE+'/raster_config.json',io.BASE+'/raster_run',io.BASE+'/raster_audit.json',io.BASE+'/captures',io.BASE+'/source_view_intent.json'];assert all(not io.local(p).exists()for p in missing)
    bindings.update({p:io.sha(p)for p in paths});io.storage();io.verify()
    from tools.E1089_pair_links import save_final
    save_final(io.BASE+'/independent_audit.json',dict(utc=io.now(),P0='PASS_SCOPED_PROVENANCE',status=projection['status']if projection is not None else'CONDITIONAL_TECHNICAL_GATE_NOT_READY',primary=projection['primary']if projection is not None else None,projection=projection,stages=stages,source_image_calls=sourcecalls,human_pixel_emissions=emissions,observer_count=1 if emissions else 0,independent_physical_verification=False,conditional_original_missing_paths=missing,all_owned_children_ended=True,bindings=bindings));print('E1089 declared conditional phases/whole paired record finalized; no source replay or native inference.')
def render_summary(a):
    value={k:a[k]for k in ['P0','status','primary','projection','stages','source_image_calls','human_pixel_emissions','observer_count','independent_physical_verification']};s=io.read(io.SPEC);payload=json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii');assert len(payload)<=s['summary_payload_cap'];raw=b'E1089 COMPLETE CONDITIONAL ONE-OBSERVER GRAPHIC/LABEL RECORD\n'+payload+b'\nNo primitives, pen contacts, encoder or Voynich meaning established.\n';assert len(raw)<=s['view_cap'];return raw
def prepare():
    permit();io.guard('OP_E1089_final_v1');a=io.read(io.BASE+'/independent_audit.json');assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['all_owned_children_ended']and io.verify_map(a['bindings']);raw=render_summary(a);root=io.BASE+'/reading';io.local(root).mkdir(exist_ok=False);io.local(root+'/common_ascii.txt').open('xb').write(raw);io.write(root+'/intent.json',dict(utc=io.now(),path=root+'/common_ascii.txt',bytes=len(raw),SHA256=io.sha(root+'/common_ascii.txt'),once=True));print('E1089 whole bounded one-observer metadata prepared; no image replay.')
def record():
    from tools.E1085_io import exact_return
    permit();io.guard('OP_E1089_reading_prepare_v1');root=io.BASE+'/reading';i=io.read(root+'/intent.json');raw=io.local(i['path']).read_bytes();assert len(raw)==i['bytes']and io.sha(i['path'])==i['SHA256']and exact_return(io.read(root+'/original_tool_return.json'),raw);io.write(root+'/return.json',dict(utc=io.now(),status='COMPLETE',whole_exact_bytes_received=True,original_tool_return_SHA256=io.sha(root+'/original_tool_return.json')));print('E1089 whole one-observer metadata original verified once.')
