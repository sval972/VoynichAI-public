from pathlib import Path
import sys,copy,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,now,BASE
from tools.E896_evaluate import evaluate
from tools.E896_reader import text
p=read(BASE+'/qualification_v2/p.json');acq=dict(GETs_started=1,success=True,EOF=True,stream_SHA256=p['SHA256'],entity_bytes=p['entity_bytes']);pipe=dict(complete=True,all_children_ended=True)
ev=evaluate(acq,p,p,pipe);assert ev['technical_ready'] and ev['prediction_at_least_one_literal_Voynich_title']
cases=1
for what in ['missing_reference','changed_DOI','wrong_SHA','failed_request','no_EOF','second_GET','child_alive','incomplete_pipeline']:
 a=copy.deepcopy(acq);q=copy.deepcopy(p);r=copy.deepcopy(pipe)
 if what=='missing_reference':q=None
 if what=='changed_DOI':q['metadata']['records'][0]['DOI']='tampered'
 if what=='wrong_SHA':a['stream_SHA256']='0'*64
 if what=='failed_request':a['success']=False
 if what=='no_EOF':a['EOF']=False
 if what=='second_GET':a['GETs_started']=2
 if what=='child_alive':r['all_children_ended']=False
 if what=='incomplete_pipeline':r['complete']=False
 v=evaluate(a,p,q,r);assert not v['technical_ready'] and v['prediction_at_least_one_literal_Voynich_title']is None;cases+=1
wrong=copy.deepcopy(p);wrong['metadata']['records'][0]['literal_Voynich_title']=False
negative=evaluate(acq,wrong,wrong,pipe);assert negative['technical_ready'] and negative['prediction_at_least_one_literal_Voynich_title']is False;cases+=1
audit=dict(P0='PASS_SCOPED_PROVENANCE',evaluation=ev,known_prior_DOI_overlap=[]);s=text(audit);assert 'REDACTME'not in s and 'RAW_ABSTRACT_NEVER_PROJECTED'not in s and len(s)<32000
huge=copy.deepcopy(audit);huge['evaluation']['metadata']['records']=[{'titles':['🌿'*384]}]*20
try:text(huge)
except ValueError:pass
else:raise AssertionError('oversized summary accepted')
write(BASE+'/qualification_final.json',dict(utc=now(),status='PASS',case_count=cases,cap_and_taint_checks=True,actual_network_or_sources=0))
print('E896 final qualification PASS: 10 readiness cases plus cap/taint; no actual sources')
