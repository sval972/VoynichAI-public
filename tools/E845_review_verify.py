from tools import E845_io as io
from tools.E845_review import CATEGORIES
def check(base,contexts):
 i=io.read(base+'/intent.json');r=io.read(base+'/return.json');raw=io.read(r['input_path'])
 assert r['input_sha256']==io.sha(r['input_path']) and r['intent_sha256']==io.sha(base+'/intent.json') and i['utc']<=r['utc']
 assert set(raw)=={'status','complete_contexts','note'} and r['status']==raw['status'] and r['complete_contexts']==raw['complete_contexts'] and r['note']==raw['note'] and type(r['complete_contexts']) is int and 0<=r['complete_contexts']<=i['contexts']
 assert r['status'] in ['COMPLETE','PARTIAL','TRUNCATED'] and (r['status']=='COMPLETE')==(r['complete_contexts']==i['contexts']) and r['single_display_only'] is True
 if r['status']!='COMPLETE':assert not io.local(base+'/annotations.json').exists();return 'PARTIAL_OR_UNKNOWN'
 a=io.read(base+'/annotations.json');v=io.read(a['input_path']);assert a['input_sha256']==io.sha(a['input_path']) and a['observations']==v['observations'] and r['utc']<=a['utc'] and a['semantic_observers']==1 and a['external_confirmation'] is False and a['semantic_truth_independently_verified'] is False and len(a['observations'])==i['contexts']==len(contexts)
 for j,x in enumerate(a['observations']):assert x['ordinal']==contexts[j]['ordinal']==j and type(x['ordinal']) is int and x['category'] in CATEGORIES and x['confidence'] in ['HIGH','MEDIUM','LOW','UNKNOWN'] and 1<=len(x['reason'])<=1500 and 1<=len(x['uncertainty'])<=1500
 return 'COMPLETE_SINGLE_OBSERVER_CONTEXT_REVIEW'
