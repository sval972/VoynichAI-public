"""Deterministic E045 slots; no image or score information accepted."""
from hashlib import sha256
from collections import defaultdict
RELATIONS=('RM','LM','IIN_M')
def rank(key):return sha256(('E045-v1|'+key).encode()).hexdigest(),key
def event_rank(e):return rank('event|'+e['id'])
def select(events):
 groups=defaultdict(list)
 for e in events:
  if e['included']:groups[e['relation'],e['base'],e['folio_group']].append(e)
 slots=[];pair_candidates={};reverse=[]
 def choose_side(g,side,role):return min((e for e in g if e['side']==side and e['line_role']==role),key=event_rank)
 for rel in RELATIONS:
  keys=[k for k,g in groups.items() if k[0]==rel and any(e['side']=='A' and e['line_role']=='interior' for e in g) and any(e['side']=='B' and e['line_role']=='last' for e in g)]
  keys.sort(key=lambda k:rank('pair|'+'|'.join(k)));pair_candidates[rel]=[dict(key=list(k),rank=rank('pair|'+'|'.join(k))[0]) for k in keys]
  for side,role,suffix in [('A','interior','A'),('B','last','M')]:
   e=choose_side(groups[keys[0]],side,role) if keys else None;slots.append(dict(slot='P_'+rel+'_'+suffix,event_id=e['id'] if e else None,reason='ordinary_pair',group=list(keys[0]) if keys else None))
 anchors={}
 for k,g in groups.items():
  alternatives=[e for e in g if e['side']=='A']
  if not alternatives:continue
  for e in g:
   if e['side']!='B':continue
   a=anchors.setdefault(e['occurrence_id'],dict(occurrence_id=e['occurrence_id'],event_ids=[],proposals=[]));a['event_ids'].append(e['id']);a['proposals'].append(dict(relation=k[0],base=k[1],folio_group=k[2],counterpart=alternatives[0]['token'],partner_ids=sorted(x['id'] for x in alternatives)))
 anchor_candidates=[]
 for a in anchors.values():
  a['event_ids'].sort();a['proposals'].sort(key=lambda q:(q['counterpart'],q['relation']));a['distinct_counterparts']=sorted(set(q['counterpart'] for q in a['proposals']));a['rank']=rank('ambiguous|'+a['occurrence_id'])[0]
  if len(a['distinct_counterparts'])>=2:anchor_candidates.append(a)
 anchor_candidates.sort(key=lambda a:rank('ambiguous|'+a['occurrence_id']));chosen=anchor_candidates[0] if anchor_candidates else None;lookup={e['id']:e for e in events}
 ae=min((lookup[i] for i in chosen['event_ids']),key=event_rank) if chosen else None;slots.append(dict(slot='A_M',event_id=ae['id'] if ae else None,reason='ambiguous_anchor',group=None))
 for i in range(3):
  word=chosen['distinct_counterparts'][i] if chosen and i<len(chosen['distinct_counterparts']) else None
  choices={pid for q in chosen['proposals'] if q['counterpart']==word for pid in q['partner_ids']} if word else set();e=min((lookup[j] for j in choices),key=event_rank) if choices else None;slots.append(dict(slot='A_'+str(i+1),event_id=e['id'] if e else None,reason='ambiguous_partner',counterpart=word,group=None))
 for k,g in groups.items():
  if any(e['side']=='B' and e['line_role']=='interior' for e in g) and any(e['side']=='A' and e['line_role']=='last' for e in g):reverse.append(k)
 reverse.sort(key=lambda k:rank('reverse|'+'|'.join(k)))
 for side,role,suffix in [('B','interior','M'),('A','last','A')]:
  e=choose_side(groups[reverse[0]],side,role) if reverse else None;slots.append(dict(slot='R_'+suffix,event_id=e['id'] if e else None,reason='reverse_pair',group=list(reverse[0]) if reverse else None))
 return dict(slots=slots,pair_candidates=pair_candidates,ambiguous_candidates=anchor_candidates,reverse_candidates=[dict(key=list(k),rank=rank('reverse|'+'|'.join(k))[0]) for k in reverse])
