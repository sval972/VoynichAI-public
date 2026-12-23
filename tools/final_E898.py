from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E898_contract import assess,FIELDS
B='results/E898/v1';a=read(B+'/retention_audit.json')
for p,h in a['bindings'].items():assert sha(p)==h,p
ret=read(B+'/reading/return.json');inp=read('data/metadata/E898_reading_input.json');intent=read(B+'/reading/intent.json');obs=read('data/metadata/E898_documentary_assessment.json')
assert ret['status']==inp['status']=='COMPLETE_WINDOW'and ret['note']==inp['note']and ret['intent_SHA256']==sha(B+'/reading/intent.json')and ret['input_SHA256']==sha('data/metadata/E898_reading_input.json')and sha(B+'/reading/projection.txt')==intent['projection_SHA256']
v=assess(a['window'],obs);independent_ready=obs['article_content_available']and sum(obs['fields'][k]['status']=='YES'for k in FIELDS[:4])==4;assert v['implementation_ready']==independent_ready
paths=list(a['bindings'])+[B+'/retention_audit.json',B+'/reading/intent.json',B+'/reading/return.json',B+'/reading/projection.txt','data/metadata/E898_reading_input.json','data/metadata/E898_documentary_assessment.json']
write(B+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1=v['P1'],evaluation=v,all_owned_children_ended=a['all_owned_children_ended'],same_human_observer_semantic_interpretation=True,independent_bytes_windows_and_gate_predicates_only=True,bindings={p:sha(p)for p in sorted(set(paths))}))
print('E898 source-specific readiness and separate semantic gate saved')
