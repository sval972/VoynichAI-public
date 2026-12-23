from pathlib import Path
import sys,copy
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E899_io import read,write,now,BASE
from tools.E899_evaluate import evaluate
from tools.E899_reader import text
p=read(BASE+'/qualification/p.json');acq=dict(GETs_started=1,success=True,EOF=True,stream_SHA256=p['SHA256'],entity_bytes=p['entity_bytes']);pipe=dict(complete=True,all_children_ended=True)
v=evaluate(acq,p,p,pipe);assert v['technical_ready']and v['prediction_at_least_one_eligible_metadata_candidate']
for mode in ['no_q','corrupt','SHA','EOF','success','attempt','complete','children']:
 a=copy.deepcopy(acq);q=copy.deepcopy(p);r=copy.deepcopy(pipe)
 if mode=='no_q':q=None
 if mode=='corrupt':q['metadata']['records'][0]['title']='CORRUPTED'
 if mode=='SHA':a['stream_SHA256']='0'*64
 if mode=='EOF':a['EOF']=False
 if mode=='success':a['success']=False
 if mode=='attempt':a['GETs_started']=True
 if mode=='complete':r['complete']=False
 if mode=='children':r['all_children_ended']=False
 z=evaluate(a,p,q,r);assert not z['technical_ready']and z['prediction_at_least_one_eligible_metadata_candidate']is None
negative=copy.deepcopy(p);negative['metadata']['prediction_at_least_one_eligible_metadata_candidate']=False;negative['metadata']['first_eligible_candidate']=None;assert evaluate(acq,negative,negative,pipe)['prediction_at_least_one_eligible_metadata_candidate']is False
assert len(text(dict(P0='PASS_SCOPED_PROVENANCE',evaluation=v)))<32000
worst=copy.deepcopy(v);worst['metadata']['records']=[{'title':'🌿'*400}]*10
try:text(dict(P0='PASS',evaluation=worst))
except ValueError:pass
else:raise AssertionError('cap not enforced')
write(BASE+'/qualification/gates.json',dict(utc=now(),status='PASS',readiness_cases=10,cap_checked=True,actual_source_or_network_reads=0))
print('E899 readiness gates and human cap qualification PASS')
