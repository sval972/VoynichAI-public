from pathlib import Path
R=Path(__file__).resolve().parents[1]
text=(R/'tools/E1070_lifecycle.py').read_text().replace('E1070','E1071')
a=text.index('def parent():');b=text.index('def freeze():',a)
text=text[:a]+'''def parent():
 s=io.read(io.SPEC);assert io.sha(s['capture'])==s['capture_SHA256']and io.local(s['capture']).stat().st_size==s['capture_bytes']<=s['capture_cap']
 assert io.sha(s['original_image'])==s['original_image_SHA256']and io.local(s['original_image']).stat().st_size==s['original_image_bytes']<=s['decoded_cap']
 stop=io.read('data/metadata/E1070_image_delivery_stop.json');assert stop['observer_image_emissions']==0 and stop['primary']is None and all(not io.local(p).exists()for p in stop['original_missing_paths'])
 assert io.read('data/metadata/E1069_process_outcome.json')['primary']is True
'''+text[b:]
text=text.replace("for p in [s['alias'],io.BASE+'/view/intent.json'","for p in [s['memory_alias'],io.BASE+'/delivery_config.json',io.BASE+'/delivery_run',io.BASE+'/view/intent.json'")
a=text.index('def prepare_view():');b=text.index('def actual():',a)
replacement='''def delivery():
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
'''
text=text[:a]+replacement+text[b:]
text=text.replace("io.BASE+'/view/original_tool_return.json',io.BASE+'/view/validated_return.json',io.BASE+'/view/return.json',s['alias']","io.BASE+'/view/return.json',io.BASE+'/delivery_audit.json',io.BASE+'/delivery_config.json',io.BASE+'/delivery_intent.json',s['memory_alias']")
with(R/'tools/E1071_lifecycle.py').open('x',encoding='utf8',newline='\n')as f:f.write(text)
for method,name in [('freeze','freeze'),('launch','launch'),('delivery','delivery'),('prepare_view','view_prepare'),('record_view','view_record'),('actual','final'),('prepare','prepare'),('record','record')]:
    code="from pathlib import Path\nimport sys\nsys.path.insert(0,str(Path(__file__).resolve().parents[1]))\nfrom tools.E1071_lifecycle import "+method+'\n'+method+'()\n'
    with(R/('tools/run_E1071_'+name+'_OP.py')).open('x',encoding='utf8',newline='\n')as f:f.write(code)
print('E1071 first-display consumer lifecycle created; old E1070paths stay absent, no payload decoded yet.')
