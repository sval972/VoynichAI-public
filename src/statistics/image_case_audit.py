"""E033 frozen case selection. No pixel inspection or transcription correction."""
import hashlib

def rank(key):return hashlib.sha256(('E033-v1|'+key).encode('utf-8')).hexdigest()
def select(frame):
 if len({e['id'] for e in frame})!=len(frame):raise ValueError('Duplicate frame IDs')
 if any(e['line_role'] not in ('interior','last') or e['ending'] not in ('r','m') for e in frame):raise ValueError('Invalid frame')
 out=[]
 def choose(slot,reason,candidates,key):
  e=min(candidates,key=key) if candidates else None
  out.append(dict(slot=slot,reason=reason,event_id=e['id'] if e else None))
 choose('D1','worst_f24',[e for e in frame if e['folio_group']=='f24'],lambda e:(e['gain'],e['id']))
 choose('D2','worst_outside_f24',[e for e in frame if e['folio_group']!='f24'],lambda e:(e['gain'],e['id']))
 choose('D3','largest_gain',frame,lambda e:(-e['gain'],e['id']))
 choose('D4','locus_witness_disagreement',[e for e in frame if not e['witness_agreement']],lambda e:(rank('disagreement|'+e['id']),e['id']))
 eligible=[e for e in frame if e['witness_agreement'] and e['standalone_compatible']]
 rb={e['base'] for e in eligible if (e['line_role'],e['ending'])==('interior','r')}
 mb={e['base'] for e in eligible if (e['line_role'],e['ending'])==('last','m')}
 bases=rb&mb;b=min(bases,key=lambda x:(rank('pair|'+x),x)) if bases else None
 for slot,role,c in [('P1','interior','r'),('P2','last','m')]:
  choose(slot,'same_base_'+role+'_'+c,[e for e in eligible if e['base']==b and e['line_role']==role and e['ending']==c],lambda e:(rank('pair-event|'+e['id']),e['id']))
 for i,(role,c) in enumerate([('interior','r'),('interior','m'),('last','r'),('last','m')],1):
  st=role+'_'+c
  choose('C'+str(i),'score_independent_'+st,[e for e in frame if e['line_role']==role and e['ending']==c],lambda e:(rank('control|'+st+'|'+e['id']),e['id']))
 return out
