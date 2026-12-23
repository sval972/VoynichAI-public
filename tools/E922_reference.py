from tools.E921_reference import resolve
def normalize(source,expected_role):
 name='DIBCO 2011 Dataset and Evaluation Tool'
 if type(source)!=dict or set(source)!={'role','source_SHA256','entity_bytes','status','metadata','error_type'}:raise ValueError('source keys')
 if expected_role not in ('producer','reference')or source['role']!=expected_role or source['status']!='HTML_METADATA'or source['error_type']is not None:raise ValueError('role/status')
 size=source['entity_bytes'];sha=source['source_SHA256']
 if type(size)!=int or size<0 or size>2097152 or type(sha)!=str or len(sha)!=64 or any(ch not in '0123456789abcdef'for ch in sha):raise ValueError('identity')
 data=source['metadata']
 if type(data)!=dict or 'anchors'not in data or type(data['anchors'])!=list or len(data['anchors'])>512:raise ValueError('metadata')
 found=[];position=0
 for row in data['anchors']:
  if type(row)!=dict or set(row)!={'index','complete','label','raw_href','public_static_URL'}:raise ValueError('row keys')
  index=row['index'];label=row['label'];complete=row['complete']
  if type(index)!=int or index!=position or type(complete)!=bool or type(label)!=str or len(label)>256 or ' '.join(label.split())!=label:raise ValueError('row type/order')
  for key in ('raw_href','public_static_URL'):
   val=row[key]
   if val is not None and(type(val)!=str or len(val)>2048):raise ValueError('URL field')
  if label.casefold()==name.casefold():
   destination=resolve(row['raw_href'])if complete else None
   if row['public_static_URL']!=destination:raise ValueError('derived URI')
   good=destination is not None;reason='STATIC_POINTER_ONLY'if good else'INCOMPLETE_ANCHOR'if not complete else'INELIGIBLE_STATIC_URI'
   found.append({'anchor_index':position,'label':label,'complete':complete,'raw_href':row['raw_href'],'resolved_URL':destination,'eligible':good,'reason':reason})
  position+=1
 if len(found)>8:raise ValueError('named cap')
 destinations=[];unknown=False
 for x in found:
  if not x['eligible']:unknown=True
  elif x['resolved_URL']not in destinations:destinations.append(x['resolved_URL'])
 first=found[0]if found else None;answer=first is not None and first['eligible']and not unknown and len(destinations)==1
 return dict(source_SHA256=sha,named_label=name,named_match_count=len(found),named_matches=found,first_named_candidate=first,
  ambiguous_destinations=len(destinations)>1,unresolved_named_candidate=unknown,unique_eligible_destinations=destinations,
  selected_named_pointer=first if answer else None,prediction_pass=answer,same_source_metadata_not_new_provider_authentication=True)
