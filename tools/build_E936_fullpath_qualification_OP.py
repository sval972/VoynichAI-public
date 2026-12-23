from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import sha,write,now
source='tools/qualify_E936_observations.py';s=(R/source).read_text('utf8');s=s.replace("q=io.BASE+'/qualification/observations'","q=io.BASE+'/qualification/observation_fullpath_v2'")
old="stem=q+'/fresh_'+str(len(entries));obs=stem+'_obs.json';view=stem+'_view.json';pre=stem+'_pre.json';io.write(obs,o);io.write(view,dict(status='COMPLETE'if full else'PARTIAL'));io.write(pre,dict(P0='PASS_SCOPED_PROVENANCE',ready_for_registered_one_view=True,all_owned_children_ended=True));a=run(pre,view,obs,stem,stem+'_final.json','qualification');"
new="""stem=q+'/fresh_'+str(len(entries));obs=stem+'_obs.json';view=stem+'_view.json';pre=stem+'_pre.json';io.write(obs,o)
 payload_path=q+'/fixture.png';fixture=io.read('data/metadata/E934_owned_fixture.json');metrics={k:fixture[k]for k in ['bytes','SHA256','dimensions']}
 if not io.local(payload_path).exists():io.local(payload_path).open('xb').write(io.local(fixture['path']).read_bytes())
 ip=stem+'_intent.json';cp=stem+'_capture.json';i=dict(PNG_bytes=metrics['bytes'],PNG_SHA256=metrics['SHA256'],dimensions=metrics['dimensions'],call_args=dict(path=str(io.local(payload_path)),detail='original'),payload_path=payload_path)
 c=dict(status='MATCHED_PNG_RETURN',emit_ready=True,bytes=metrics['bytes'],SHA256=metrics['SHA256'],dimensions=metrics['dimensions'],detail='original',returned_declared_MIME='application/octet-stream',presentation_MIME='image/png',MIME_prefix_only_conversion=True,base64_characters_unchanged=True,payload_retained_as=payload_path,payload_retained_via_same_size_SHA256=True)
 io.write(ip,i);io.write(cp,c);io.write(view,dict(status='COMPLETE'if full else'PARTIAL',intent_SHA256=io.sha(ip),capture_receipt_SHA256=io.sha(cp),qualification_intent_path=ip,qualification_capture_path=cp,qualification_payload_path=payload_path));io.write(pre,dict(P0='PASS_SCOPED_PROVENANCE',ready_for_registered_one_view=True,all_owned_children_ended=True,pixels=dict(PNG=metrics)));a=run(pre,view,obs,stem,stem+'_final.json','qualification');"""
assert s.count(old)==1;s=s.replace(old,new);s=s.replace("io.BASE+'/observation_qualification.json'","io.BASE+'/observation_fullpath_qualification_v2.json'")
marker="io.write(io.BASE+'/observation_fullpath_qualification_v2.json',"
extra="""corruptions=[]
for number,(name,key,value)in enumerate([('wrong_captureSHA','SHA256','b'*64),('float_dimensions','dimensions',[11.,7]),('wrong_conversion','MIME_prefix_only_conversion',False),('wrong_retention','payload_retained_as','other.png'),('wrong_detail','detail','high')]):
 stem=q+'/corrupt_'+str(number);original_view=io.read(view);old_capture=io.read(original_view['qualification_capture_path']);old_capture[key]=value;cp=stem+'_capture.json';io.write(cp,old_capture);original_view['qualification_capture_path']=cp;original_view['capture_receipt_SHA256']=io.sha(cp);vp=stem+'_view.json';io.write(vp,original_view)
 try:run(pre,vp,source,stem,stem+'_final.json','qualification')
 except(ValueError,AssertionError):pass
 else:raise AssertionError(name)
 assert not io.local(stem+'_final.json').exists()
 for role in ['A','B']:
  t=io.read(stem+'/'+role+'_terminal.json');assert t['returncode']==0 and t['child_ended']and not t['timeout']
 corruptions.append(dict(name=name,expected_final_ABSENT=stem+'_final.json',all_actors_0_ended=True))
io.write(io.BASE+'/fullpath_corruption_qualification_v2.json',dict(status='PASS',cases=corruptions,source_free=True))
"""
assert s.count(marker)==1;s=s.replace(marker,extra+marker)
dest='tools/qualify_E936_observations_v2.py';(R/dest).open('x',encoding='utf8').write(s)
write('data/metadata/E936_fullpath_qualification_note.json',dict(utc=now(),source_script=source,source_SHA256=sha(source),new_script=dest,new_script_SHA256=sha(dest),v1_results_preserved=True,reason='Complete-final capture link branch now common to actual and ownedqualification; exercise full write/reread plus five expected rejected finals',no_actual_source_or_view=True))
print('E936 separate full-final-path qualification prepared; v1 preserved.')
