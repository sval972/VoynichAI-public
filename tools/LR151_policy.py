import re
from tools.LR144_policy import tool_text,span,stop as old_stop
URL='https://arxiv.org/abs/2608.17096'
ARGS=dict(open=[dict(ref_id=URL)],response_length='long')
BOOLS=['readable','shared_stop','explicit_wrong_identity','partial_coverage','metadata_identity','history_complete','original_body_or_code_read']

def plan(args):
 if args!=ARGS:raise ValueError('one exact version-record open only')
 return True
def stop(s):return old_stop(s) or 'access denied' in (s or '').casefold()
def observation(s,d):
 for k in BOOLS:assert type(d[k]) is bool
 assert d['shared_stop']==stop(s) and not d['original_body_or_code_read']
 assert type(d['anchors']) is list and type(d['versions']) is list and len(d['versions'])<=100
 if not s:assert not d['anchors'] and not d['versions'] and not d['readable'] and not d['metadata_identity'] and not d['history_complete']
 else:assert d['anchors']
 for a in d['anchors']:assert span(s,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']}
 if d['metadata_identity']:
  ids=[a for a in d['anchors'] if a['role']=='ID'];authors=[a for a in d['anchors'] if a['role']=='AUTHORS']
  assert len(ids)==len(authors)==1 and '2608.17096' in ids[0]['literal']
  assert all(re.search(r'\b'+v+r'\b',authors[0]['literal'],re.I) for v in ['Rozanova','Temerev'])
 histories=[a for a in d['anchors'] if a['role']=='HISTORY']
 if d['history_complete']:assert len(histories)==1 and d['versions'] and re.search(r'submission\s+history|version\s+history',histories[0]['literal'],re.I)
 nums=[];last=-1
 for v in d['versions']:
  assert set(v)=={'number','date_literal','line_anchor'} and type(v['number']) is int and 1<=v['number']<=100 and v['number'] not in nums
  a=v['line_anchor'];assert span(s,a['literal'],a['start'])==a and re.search(r'\bv'+str(v['number'])+r'\b',a['literal']) and type(v['date_literal']) is str and v['date_literal'] and v['date_literal'] in a['literal']
  assert a['start']>last;last=a['start'];nums.append(v['number'])
  if d['history_complete']:assert histories[0]['start']<=a['start']<a['end']<=histories[0]['end']
 if d['history_complete']:assert set(nums)==set(range(1,max(nums)+1))
 if not s or d['shared_stop'] or not d['readable'] or d['explicit_wrong_identity']:p1='NOT_READY'
 elif d['partial_coverage'] or not d['metadata_identity'] or not d['history_complete']:p1='UNKNOWN'
 else:p1='PRIMARY_WORK_METADATA_ONLY'
 p2=('NEW_VERSION_METADATA_LEAD_ONLY' if max(nums)>1 else 'NO_NEWER_VERSION_IN_RECORDED_HISTORY') if p1=='PRIMARY_WORK_METADATA_ONLY' else 'VERSION_NOT_CONFIRMED'
 return dict(P1=p1,P2=p2,P3='NO_NEW_SOURCE_OR_RULES_ADMITTED')
