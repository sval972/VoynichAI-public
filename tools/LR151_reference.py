"""Independent literal/version checker; no producer imports or live-currency claim."""
import re
from tools.LR144_reference import text,blocked,anchor

def plan(a):
 if a!={'open':[{'ref_id':'https://arxiv.org/abs/2608.17096'}],'response_length':'long'}:raise ValueError('exact record only')
 return True
def stop(s):return blocked(s) or 'access denied' in (s or '').lower()
def observation(s,d):
 for field in ('readable','shared_stop','explicit_wrong_identity','partial_coverage','metadata_identity','history_complete','original_body_or_code_read'):assert type(d[field]) is bool
 assert d['shared_stop']==stop(s) and d['original_body_or_code_read'] is False
 assert isinstance(d['anchors'],list) and isinstance(d['versions'],list) and len(d['versions'])<=100
 if not s:assert d['anchors']==[] and d['versions']==[] and all(d[k] is False for k in ('readable','metadata_identity','history_complete'))
 else:assert len(d['anchors'])>0
 groups={}
 for a in d['anchors']:
  assert anchor(s,a['literal'],a['start'])==dict(start=a['start'],end=a['end'],literal=a['literal'])
  groups.setdefault(a['role'],[]).append(a)
 if d['metadata_identity']:
  assert len(groups.get('ID',[]))==1 and len(groups.get('AUTHORS',[]))==1
  assert '2608.17096' in groups['ID'][0]['literal']
  author=groups['AUTHORS'][0]['literal'].casefold();assert re.search(r'\brozanova\b',author) and re.search(r'\btemerev\b',author)
 if d['history_complete']:
  assert len(groups.get('HISTORY',[]))==1 and len(d['versions'])>0
  history=groups['HISTORY'][0];assert re.search(r'(submission|version)\s+history',history['literal'],re.I)
 numbers=[];positions=[]
 for v in d['versions']:
  assert set(v.keys())=={'number','date_literal','line_anchor'}
  n=v['number'];assert type(n) is int and n>=1 and n<=100 and n not in numbers
  loc=v['line_anchor'];assert anchor(s,loc['literal'],loc['start'])==loc
  assert re.search(r'\bv'+str(n)+r'\b',loc['literal']) and isinstance(v['date_literal'],str) and len(v['date_literal'])>0 and v['date_literal'] in loc['literal']
  if d['history_complete']:assert history['start']<=loc['start'] and loc['end']<=history['end']
  numbers.append(n);positions.append(loc['start'])
 assert positions==sorted(set(positions))
 if d['history_complete']:assert sorted(numbers)==list(range(1,max(numbers)+1))
 good=bool(s) and not d['shared_stop'] and d['readable'] and not d['explicit_wrong_identity']
 if not good:a='NOT_READY'
 elif d['partial_coverage'] or not(d['metadata_identity'] and d['history_complete']):a='UNKNOWN'
 else:a='PRIMARY_WORK_METADATA_ONLY'
 b='VERSION_NOT_CONFIRMED'
 if a=='PRIMARY_WORK_METADATA_ONLY':b='NEW_VERSION_METADATA_LEAD_ONLY' if any(n>1 for n in numbers) else 'NO_NEWER_VERSION_IN_RECORDED_HISTORY'
 return {'P1':a,'P2':b,'P3':'NO_NEW_SOURCE_OR_RULES_ADMITTED'}
