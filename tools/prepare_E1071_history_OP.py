from pathlib import Path
import sys,subprocess
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
s=read('data/metadata/E1070_input_spec.json');stop=read('data/metadata/E1070_image_delivery_stop.json');assert stop['observer_image_emissions']==0 and stop['view_image_calls']==1 and all(not(R/p).exists()for p in stop['original_missing_paths'])
capture='results/E1070/v1/view/original_tool_return.json'
for suffix,url,digest in [('overview',s['url'],s['source_SHA256']),('retained_return',None,sha(capture))]:
    cmd=[sys.executable,'-B','-X','utf8',str(R/'tools/lookup_source_history.py'),'--sha256',digest,'--output','data/metadata/E1071_'+suffix+'_source_history.json']
    if url:cmd+=['--url',url]
    subprocess.run(cmd,cwd=R,check=True)
write('data/metadata/E1071_source_identity_pre_review.json',dict(utc=now(),capture=capture,capture_SHA256=sha(capture),capture_bytes=(R/capture).stat().st_size,original_image=s['source'],original_image_SHA256=s['source_SHA256'],original_image_bytes=s['source_bytes'],dimensions=s['dimensions'],url=s['url'],original_call_path=str(R/s['alias']),prior_view_image_calls=1,prior_human_image_emissions=0,prior_physical_observations=0,old_E1070_budget_closed=True,new_view_image_calls=0,new_first_human_emissions_proposed=1,not_a_replay_or_readability_outcome_rescue=True))
print('E1071 exact URL/image-hash/retained-return-hash histories saved; no payload decoded or image emitted.')
