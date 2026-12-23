"""Strict old metadata schema and regex label-lead scan; no payload I/O."""
import re,hashlib
ROOT={'groups','P1','P2','f1r_metadata_candidates','no_global_absence_or_payload_admission'}
GROUP={'identity','source_label','metadata_request_status','observed_rows','partial_listing_possible','no_payload_opened'}
ROW={'status','errors','explicit_id_values','source_row_start_tag','raw_name_nodes','doc_id','raw_name_text','raw_aria_label','kind','metadata_folio_tokens','derived_pages','f1r_identity_candidate','identity_scope'}
PATTERN=re.compile(r'(?<![A-Za-z0-9])(?:calibration|calib|reference|reflector|white|dark|flatfield|flat[ _-]{1,3}field)(?![A-Za-z0-9])')
def inspect_inventory(v):
 if type(v)is not dict or set(v)!=ROOT or type(v['groups'])is not list or not 1<=len(v['groups'])<=4 or type(v['P1'])is not bool or type(v['P2'])is not str or type(v['f1r_metadata_candidates'])is not list or type(v['no_global_absence_or_payload_admission'])is not bool:raise ValueError('root')
 rows=[];count=0;occ=0
 for gi,g in enumerate(v['groups']):
  if type(g)is not dict or set(g)!=GROUP or any(type(g[k])is not str or not g[k]for k in ['identity','source_label','metadata_request_status'])or type(g['observed_rows'])is not list or type(g['partial_listing_possible'])is not bool or type(g['no_payload_opened'])is not bool:raise ValueError('group')
  for ri,r in enumerate(g['observed_rows']):
   count+=1
   if count>64:raise ValueError('row cap')
   if type(r)is not dict or set(r)!=ROW or any(type(r[k])is not str for k in ['status','source_row_start_tag','doc_id','raw_name_text','raw_aria_label','kind','identity_scope'])or not r['status']or not r['kind']or not r['identity_scope']or r['errors']!=[]or type(r['errors'])is not list or r['f1r_identity_candidate']is not True:raise ValueError('row schema')
   for key in ['explicit_id_values','raw_name_nodes','metadata_folio_tokens','derived_pages']:
    if type(r[key])is not list:raise ValueError('list fields')
   if not re.fullmatch('[A-Za-z0-9_-]{1,120}',r['doc_id'])or not r['explicit_id_values']or any(type(x)is not str or x!=r['doc_id']for x in r['explicit_id_values']):raise ValueError('ID association')
   name=r['raw_name_text']
   if not 1<=len(name)<=800:raise ValueError('label cap')
   digest=hashlib.sha256(name.encode('utf8')).hexdigest();folded=name.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZ','abcdefghijklmnopqrstuvwxyz'));matches=[dict(start=m.start(),end=m.end(),literal=name[m.start():m.end()])for m in PATTERN.finditer(folded)]
   if len(matches)>16:raise ValueError('occurrence cap')
   occ+=len(matches);rows.append(dict(group_index=gi,row_index=ri,group_identity=g['identity'],source_label=g['source_label'],doc_id=r['doc_id'],raw_name_text=name,label_UTF8_SHA256=digest,old_row_kind=r['kind'],old_row_status=r['status'],matches=matches))
 candidates=[r for r in rows if r['matches']]
 return dict(group_count=len(v['groups']),observed_row_count=count,matching_row_count=len(candidates),occurrence_count=occ,rows=rows,selected_record=candidates[0]if candidates else None,prediction_pass=bool(candidates),source_order_and_duplicates_preserved=True,label_lead_not_calibration_or_file_admission=True,no_global_resource_absence_or_physical_ink_claim=True)
