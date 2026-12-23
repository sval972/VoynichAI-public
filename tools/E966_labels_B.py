"""Independent manual token/gap scan and metadata projection."""
import string,hashlib
def inspect_inventory(value):
 if type(value)!=dict or sorted(value)!=['P1','P2','f1r_metadata_candidates','groups','no_global_absence_or_payload_admission']or type(value['groups'])!=list or len(value['groups'])not in range(1,5)or type(value['P1'])!=bool or type(value['P2'])!=str or type(value['f1r_metadata_candidates'])!=list or type(value['no_global_absence_or_payload_admission'])!=bool:raise ValueError('inventory')
 result=[];hits=0;selected=None;matching=0;alnum=set(string.ascii_letters+string.digits);idchars=alnum|set('_-');wanted={'calibration','calib','reference','reflector','white','dark','flatfield'}
 def lower(s):return ''.join(chr(ord(c)+32)if 'A'<=c<='Z'else c for c in s)
 for gi,group in enumerate(value['groups']):
  if type(group)!=dict or sorted(group)!=['identity','metadata_request_status','no_payload_opened','observed_rows','partial_listing_possible','source_label']or type(group['observed_rows'])!=list or type(group['partial_listing_possible'])!=bool or type(group['no_payload_opened'])!=bool:raise ValueError('group')
  for key in ['identity','source_label','metadata_request_status']:
   if type(group[key])!=str or len(group[key])==0:raise ValueError('group text')
  for ri,row in enumerate(group['observed_rows']):
   if len(result)>=64:raise ValueError('row limit')
   keys=['derived_pages','doc_id','errors','explicit_id_values','f1r_identity_candidate','identity_scope','kind','metadata_folio_tokens','raw_aria_label','raw_name_nodes','raw_name_text','source_row_start_tag','status']
   if type(row)!=dict or sorted(row)!=keys:raise ValueError('row fields')
   for key in ['status','source_row_start_tag','doc_id','raw_name_text','raw_aria_label','kind','identity_scope']:
    if type(row[key])!=str:raise ValueError('text')
   if not row['status']or not row['kind']or not row['identity_scope']or type(row['errors'])!=list or len(row['errors'])or row['f1r_identity_candidate']is not True:raise ValueError('old row readiness')
   for key in ['explicit_id_values','raw_name_nodes','metadata_folio_tokens','derived_pages']:
    if type(row[key])!=list:raise ValueError('list')
   did=row['doc_id']
   if len(did)not in range(1,121)or any(c not in idchars for c in did)or not row['explicit_id_values']:raise ValueError('doc ID')
   for x in row['explicit_id_values']:
    if type(x)!=str or x!=did:raise ValueError('associated ID')
   name=row['raw_name_text']
   if len(name)not in range(1,801):raise ValueError('label length')
   digest=hashlib.sha256(name.encode()).hexdigest();tokens=[];i=0
   while i<len(name):
    if name[i]not in alnum:i+=1;continue
    start=i
    while i<len(name)and name[i]in alnum:i+=1
    tokens.append((start,i,lower(name[start:i])))
   matches=[]
   for j,(lo,hi,word)in enumerate(tokens):
    end=None
    if word in wanted:end=hi
    elif word=='flat'and j+1<len(tokens):
     nlo,nhi,nword=tokens[j+1];gap=name[hi:nlo]
     if nword=='field'and len(gap)in [1,2,3]and all(c in ' _-'for c in gap):end=nhi
    if end is not None:matches.append(dict(start=lo,end=end,literal=name[lo:end]))
   if len(matches)>16:raise ValueError('matches cap')
   r=dict(group_index=gi,row_index=ri,group_identity=group['identity'],source_label=group['source_label'],doc_id=did,raw_name_text=name,label_UTF8_SHA256=digest,old_row_kind=row['kind'],old_row_status=row['status'],matches=matches);result.append(r);hits+=len(matches)
   if matches:
    matching+=1
    if selected is None:selected=r
 return dict(group_count=len(value['groups']),observed_row_count=len(result),matching_row_count=matching,occurrence_count=hits,rows=result,selected_record=selected,prediction_pass=selected is not None,source_order_and_duplicates_preserved=True,label_lead_not_calibration_or_file_admission=True,no_global_resource_absence_or_physical_ink_claim=True)
