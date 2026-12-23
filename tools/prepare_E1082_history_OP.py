from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E1074_partial_preservation import check
assert check();a=read('results/E1081/v1/independent_audit.json');assert a['primary']is True and read('results/E1081/v1/reading/return.json')['status']=='COMPLETE'
assert read('results/E1081/report_artifact_manifest.json')['status']=='pass'
spec=read('data/metadata/E1081_input_spec.json');targets=[]
for t,row in zip(spec['targets'],a['target_outcomes']):
    e=row['acquisition']['entity'];role=t['role'];assert row['role']==role and sha(e['path'])==e['sha256'];out='data/metadata/E1082_'+role+'_source_history.json'
    subprocess.run([sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--url',t['url'],'--sha256',e['sha256'],'--output',out],cwd=R,check=True)
    targets.append(dict(role=role,target_folio=t['target_folio'],url=t['url'],source=e['path'],source_SHA256=e['sha256'],source_bytes=e['retained_bytes'],dimensions=t['expected_dimensions'],history=out,prior_image_GETs=1,prior_mechanical_full_decoder_processes=2,prior_human_pixel_views=0))
write('data/metadata/E1082_fixed_pair_identity_pre_review.json',dict(utc=now(),targets=targets,parent_audit_SHA256=sha('results/E1081/v1/independent_audit.json'),no_source_image_or_capture_payload_decoded_here=True,incipit_and_cover_priming_retained=True))
print('E1082 exact pair URL/hash histories saved before physical-view registration; no new request/decode/view.')
