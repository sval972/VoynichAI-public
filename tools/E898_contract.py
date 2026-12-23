import json,hashlib
from tools.E897_contract import validate,representation
FIELDS=['source_identity','complete_generator','known_input_contract','complete_statistic','stable_artifact_locator','semantic_decoder']
def project(e,call,index=0):
 out=validate(e,call,index);mode,s=representation(e['return_value']);w=s[:16000]
 out.update(window=w,window_scalars=len(w),unread_remainder_scalars=len(s)-len(w),window_UTF8_SHA256=hashlib.sha256(w.encode('utf8')).hexdigest())
 return out
def assess(window,obs):
 if type(obs.get('article_content_available'))is not bool or set(obs.get('fields',{}))!=set(FIELDS):raise ValueError('assessment shape')
 for k,v in obs['fields'].items():
  if v.get('status')not in ['YES','NOT_VISIBLE_IN_REGISTERED_WINDOW','NOT_READY','UNKNOWN']:raise ValueError('status')
  a=v.get('anchors')
  if not isinstance(a,list)or len(a)>8 or any(not isinstance(t,str)or not t or len(t)>1000 or t not in window['window']for t in a):raise ValueError('anchor')
  if v['status']=='YES'and not a:raise ValueError('unanchored YES')
 if not obs['article_content_available']and any(v['status']=='YES'for v in obs['fields'].values()):raise ValueError('no article but affirmative method')
 ready=obs['article_content_available']and all(obs['fields'][k]['status']=='YES'for k in FIELDS[:4])
 return dict(implementation_ready=ready,prediction_at_least_one_implementation_ready_generator_and_statistic=ready if obs['article_content_available']else None,semantic_decoder_admitted=obs['article_content_available']and obs['fields']['source_identity']['status']=='YES'and obs['fields']['semantic_decoder']['status']=='YES',article_content_available=obs['article_content_available'],fields=obs['fields'],P1='READY_FOR_REGISTERED_SOURCE_SPECIFIC_REPRODUCTION'if ready else 'METHOD_NOT_READY_IN_REGISTERED_WINDOW')
