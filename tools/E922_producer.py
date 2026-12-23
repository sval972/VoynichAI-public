import re
from tools.E921_producer import locator
LABEL='DIBCO 2011 Dataset and Evaluation Tool'
def normalize(v,role):
 if type(v)is not dict or set(v)!={'role','source_SHA256','entity_bytes','status','metadata','error_type'}or role not in ['producer','reference']or v['role']!=role:raise ValueError('envelope/role')
 if v['status']!='HTML_METADATA'or v['error_type']is not None:raise ValueError('old status')
 if type(v['source_SHA256'])is not str or re.fullmatch('[0-9a-f]{64}',v['source_SHA256'])is None or type(v['entity_bytes'])is not int or not 0<=v['entity_bytes']<=2*2**20:raise ValueError('old identity')
 m=v['metadata']
 if type(m)is not dict or type(m.get('anchors'))is not list or len(m['anchors'])>512:raise ValueError('anchors')
 matches=[]
 for n,r in enumerate(m['anchors']):
  if type(r)is not dict or set(r)!={'index','complete','label','raw_href','public_static_URL'}:raise ValueError('anchor keys')
  if type(r['index'])is not int or r['index']!=n or type(r['complete'])is not bool or type(r['label'])is not str or len(r['label'])>256 or r['label']!=' '.join(r['label'].split()):raise ValueError('anchor schema')
  for key in ['raw_href','public_static_URL']:
   if r[key]is not None and(type(r[key])is not str or len(r[key])>2048):raise ValueError('href fields')
  if r['label'].casefold()!=LABEL.casefold():continue
  resolved=locator(r['raw_href'])if r['complete']else None
  if resolved!=r['public_static_URL']:raise ValueError('old URI mismatch')
  eligible=resolved is not None
  matches.append(dict(anchor_index=n,label=r['label'],complete=r['complete'],raw_href=r['raw_href'],resolved_URL=resolved,eligible=eligible,
   reason='STATIC_POINTER_ONLY'if eligible else'INCOMPLETE_ANCHOR'if not r['complete']else'INELIGIBLE_STATIC_URI'))
 if len(matches)>8:raise ValueError('named cap')
 unique=[]
 for row in matches:
  if row['eligible']and row['resolved_URL']not in unique:unique.append(row['resolved_URL'])
 unresolved=any(not x['eligible']for x in matches);conflict=len(unique)>1
 pred=bool(matches)and matches[0]['eligible']and not unresolved and len(unique)==1
 return dict(source_SHA256=v['source_SHA256'],named_label=LABEL,named_match_count=len(matches),named_matches=matches,
  first_named_candidate=matches[0]if matches else None,ambiguous_destinations=conflict,unresolved_named_candidate=unresolved,
  unique_eligible_destinations=unique,selected_named_pointer=matches[0]if pred else None,prediction_pass=pred,
  same_source_metadata_not_new_provider_authentication=True)
