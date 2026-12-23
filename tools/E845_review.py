"""Strict byte-input recorder; no implicit stdin text conversion."""
from tools import E845_io as io
CATEGORIES=['MEDICAL_DISCOURSE_OR_COORDINATED_ENUMERATION','UNINTERPRETED_LIST_OR_LEMMATA','EXPLICIT_ALLITERATION_EXERCISE','EDITORIAL_OR_CONVERSION_ANOMALY','UNKNOWN']
def receipt(value,intent):
 assert set(value)=={'status','complete_contexts','note'} and value['status'] in ['COMPLETE','PARTIAL','TRUNCATED'] and isinstance(value['note'],str) and 1<=len(value['note'])<=1000
 assert type(value['complete_contexts']) is int and 0<=value['complete_contexts']<=intent['contexts']
 assert (value['complete_contexts']==intent['contexts'])==(value['status']=='COMPLETE')
 return dict(utc=io.now(),intent_sha256=intent['intent_sha256'],status=value['status'],complete_contexts=value['complete_contexts'],note=value['note'],single_display_only=True)
def annotations(value,returned,contexts):
 assert returned['status']=='COMPLETE' and set(value)=={'observations'} and len(value['observations'])==len(contexts)
 for j,(x,c) in enumerate(zip(value['observations'],contexts)):
  assert set(x)=={'ordinal','category','confidence','reason','uncertainty'} and x['ordinal']==c['ordinal']==j and type(x['ordinal']) is int and x['category'] in CATEGORIES and x['confidence'] in ['HIGH','MEDIUM','LOW','UNKNOWN'] and isinstance(x['reason'],str) and 1<=len(x['reason'])<=1500 and isinstance(x['uncertainty'],str) and 1<=len(x['uncertainty'])<=1500
 return dict(utc=io.now(),observations=value['observations'],semantic_observers=1,external_confirmation=False,semantic_truth_independently_verified=False)
