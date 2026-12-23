from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
from tools.E897_contract import assessment,FIELDS
B='results/E897/v1';a=read(B+'/retention_audit.json')
for p,h in a['bindings'].items():assert sha(p)==h,p
intent=read(B+'/reading/intent.json');ret=read(B+'/reading/return.json');inp=read('data/metadata/E897_reading_input.json');obs=read('data/metadata/E897_documentary_assessment.json')
assert ret['status']==inp['status']=='COMPLETE_WINDOW'and ret['note']==inp['note']and ret['intent_SHA256']==sha(B+'/reading/intent.json')and ret['input_SHA256']==sha('data/metadata/E897_reading_input.json')and sha(B+'/reading/projection.txt')==intent['projection_SHA256']
v=assessment(a['windows'],obs['witnesses']);other=[]
for i,w in enumerate(a['windows']):
 o=obs['witnesses'][i];full=True
 for field in FIELDS:
  z=o['fields'][field]
  if z['status']!='YES':full=False
  else:assert z['anchors']and all(w['window'].find(t)>=0 for t in z['anchors'])
 other.append(full)
assert other==[z['full_semantic_method_admitted']for z in v['witnesses']]
paths=list(a['bindings'])+[B+'/retention_audit.json',B+'/reading/intent.json',B+'/reading/return.json',B+'/reading/projection.txt','data/metadata/E897_reading_input.json','data/metadata/E897_documentary_assessment.json']
write(B+'/independent_audit.json',dict(utc=now(),P0='PASS_SCOPED_PROVENANCE',P1='FULL_SEMANTIC_METHOD_ADMITTED'if v['any_full_semantic_method_admitted']else 'SEMANTIC_METHOD_NOT_READY_IN_REGISTERED_WINDOWS',evaluation=v,independent_byte_window_and_gate_checks=True,semantic_reading_same_observer_not_independent_expert_validation=True,all_owned_children_ended=a['all_owned_children_ended'],bindings={p:sha(p)for p in sorted(set(paths))}))
print('E897 documentary readiness final saved; source-wide conclusions not admitted')
