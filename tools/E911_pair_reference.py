"""Interpretation B: separately written schemas, evidence gates and source ordering."""
def is_index(v):return type(v)==int and v>=0 and v<=2048
def base_extension(v):
 base={'PDF_page','view_status','printed_page_labels','content_types','visible_literals','plate_or_plant_image_visible','plant_label_visible','observations','inferences','unknowns'}
 if not isinstance(v,dict)or set(v)!=base|{'botanical_specimen_visible','incidental_graphic_visible','pair_claims','documented_locators'}:return False
 if any(v[k]not in ('YES','NO','UNKNOWN')for k in ('botanical_specimen_visible','incidental_graphic_visible')):return False
 if len(v['printed_page_labels'])>32:return False
 if any(len(v[k])>16 or any(len(s)>1000 for s in v[k])for k in ('observations','inferences','unknowns')):return False
 if any(x['role']in ('PLANT_LABEL','PLATE_IDENTIFIER','CONTENTS_LOCATOR','SECTION_HEADING')and len(x['text'])>256 for x in v['visible_literals']):return False
 if not isinstance(v['pair_claims'],list)or len(v['pair_claims'])>16 or not isinstance(v['documented_locators'],list)or len(v['documented_locators'])>8:return False
 for c in v['pair_claims']:
  if not isinstance(c,dict)or set(c)!={'image_page','name_page','name_literal_index','image_plate_literal_index','name_plate_literal_index','link_basis','confidence','statement'}:return False
  if not all(is_index(c[k])for k in ('image_page','name_page','name_literal_index'))or not all(c[k]is None or is_index(c[k])for k in ('image_plate_literal_index','name_plate_literal_index')):return False
  if c['link_basis']not in ('SAME_FRAME_PRINTED_CAPTION','EXACT_SHARED_PRINTED_PLATE_IDENTIFIER')or c['confidence']not in ('HIGH','MEDIUM','LOW')or not isinstance(c['statement'],str)or not 1<=len(c['statement'])<=1000:return False
 for c in v['documented_locators']:
  if not isinstance(c,dict)or set(c)!={'literal_index','target_kind','target_literal','confidence','interpretation_note'}or not is_index(c['literal_index']):return False
  if c['target_kind']not in ('PRINTED_PAGE','PRINTED_PLATE','SECTION','OTHER')or c['confidence']not in ('HIGH','MEDIUM','LOW'):return False
  if not isinstance(c['target_literal'],str)or not 1<=len(c['target_literal'])<=256 or not isinstance(c['interpretation_note'],str)or not 1<=len(c['interpretation_note'])<=1000:return False
 return True
def pair_inventory(rows):
 if not all(extension(r)for r in rows):raise ValueError('extension schema')
 pages={r['PDF_page']:r for r in rows};pair_rows=[];locator_rows=[];dedup=[]
 def item(page,index,kind):
  if page not in pages or index is None or index>=len(pages[page]['visible_literals']):return None
  x=pages[page]['visible_literals'][index]
  if x['role']!=kind or x['basis']!='PRINTED_PUBLICATION'or x['confidence']!='HIGH':return None
  return x
 for row in rows:
  page=row['PDF_page']
  for order,c in enumerate(row['pair_claims']):
   image=c['image_page'];named=c['name_page'];value=None;usable=True
   for n in (image,named):
    if n<25 or n>32 or n not in pages or n>page or pages[n]['view_status']!='COMPLETE':usable=False
   if row['view_status']!='COMPLETE'or not usable:why='INCOMPLETE_OUTSIDE_OR_FUTURE_REFERENCE'
   elif c['confidence']!='HIGH':why='LINK_CONFIDENCE_NOT_HIGH'
   elif pages[image]['botanical_specimen_visible']!='YES':why='SPECIMEN_NOT_CONFIRMED'
   elif pages[named]['plant_label_visible']!='YES':why='PLANT_LABEL_PRESENCE_NOT_CONFIRMED'
   else:
    value=item(named,c['name_literal_index'],'PLANT_LABEL')
    if value is None:why='NAME_LITERAL_NOT_HIGH_PRINTED_LABEL'
    elif c['link_basis']=='SAME_FRAME_PRINTED_CAPTION':
     okay=image==named and c['image_plate_literal_index']is None and c['name_plate_literal_index']is None
     why='ELIGIBLE_SOURCE_PAIR_ONLY'if okay else'SAME_FRAME_CAPTION_REFERENCE_NOT_QUALIFIED'
    else:
     left=item(image,c['image_plate_literal_index'],'PLATE_IDENTIFIER');right=item(named,c['name_plate_literal_index'],'PLATE_IDENTIFIER')
     okay=left is not None and right is not None and left['text']==right['text']
     why='ELIGIBLE_SOURCE_PAIR_ONLY'if okay else'EXACT_SHARED_HIGH_PRINTED_PLATE_ID_REQUIRED'
   identity=[image,named,c['name_literal_index']]
   if why=='ELIGIBLE_SOURCE_PAIR_ONLY':
    if identity in dedup:why='DUPLICATE_LINK_RETAINED'
    else:dedup.append(identity)
   pair_rows.append(dict(record_page=page,claim_index=order,claim=c,eligible=why=='ELIGIBLE_SOURCE_PAIR_ONLY',reason=why,name_literal=value))
  for order,c in enumerate(row['documented_locators']):
   index=c['literal_index'];value=row['visible_literals'][index]if index<len(row['visible_literals'])else None
   if row['view_status']!='COMPLETE':why='INCOMPLETE_PAGE'
   elif c['confidence']!='HIGH'or c['target_kind']=='OTHER':why='LOCATOR_CLAIM_NOT_QUALIFIED'
   elif value is None or value['role']not in ('CONTENTS_LOCATOR','SECTION_HEADING')or value['basis']!='PRINTED_PUBLICATION'or value['confidence']!='HIGH':why='LOCATOR_LITERAL_NOT_HIGH_PRINTED'
   elif c['target_literal']not in value['text']:why='TARGET_NOT_LITERAL_SUBSTRING'
   else:why='ELIGIBLE_DOCUMENTED_LOCATOR_ONLY'
   locator_rows.append(dict(record_page=page,claim_index=order,claim=c,eligible=why=='ELIGIBLE_DOCUMENTED_LOCATOR_ONLY',reason=why,source_literal=value))
 acceptable=[x for x in pair_rows if x['eligible']]
 acceptable.sort(key=lambda x:(x['claim']['image_page'],x['claim']['name_page'],x['claim']['name_literal_index'],x['record_page'],x['claim_index']))
 located=[x for x in locator_rows if x['eligible']]
 located.sort(key=lambda x:(x['record_page'],x['claim']['literal_index'],x['claim_index']))
 complete=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'];whole=len(rows)==8 and complete==list(range(25,33))
 return dict(complete_pages=complete,all_fixed_pages_complete=whole,
  botanical_specimen_pages=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'and r['botanical_specimen_visible']=='YES'],
  incidental_graphic_pages=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'and r['incidental_graphic_visible']=='YES'],
  plant_label_presence_pages=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'and r['plant_label_visible']=='YES'],
  pair_claims=pair_rows,eligible_pair_count=len(acceptable),selected_pair=acceptable[0]if acceptable else None,
  locator_claims=locator_rows,eligible_locator_count=len(located),selected_locator=located[0]if located else None,
  primary_prediction_pass=(len(acceptable)>0)if whole else None,locator_does_not_rescue_prediction=True,
  source_pair_only_no_extraction_model_biological_native_or_XMLalignment_admission=True)

import re
def extension(v):
 old={'PDF_page','view_status','printed_page_labels','content_types','visible_literals','plate_or_plant_image_visible','plant_label_visible','observations','inferences','unknowns','botanical_specimen_visible','incidental_graphic_visible','pair_claims','documented_locators'}
 if not isinstance(v,dict)or set(v)!=old|{'plate_number_claims'}:return False
 if not base_extension({k:v[k]for k in old}):return False
 if not isinstance(v['plate_number_claims'],list)or len(v['plate_number_claims'])>8:return False
 for c in v['plate_number_claims']:
  if not isinstance(c,dict)or set(c)!={'literal_index','ordinal','context','confidence','statement'}:return False
  if not is_index(c['literal_index'])or not is_index(c['ordinal']):return False
  if c['context']not in ('EXPLICIT_PLATE_WORD','ISOLATED_NUMBER_ON_BOTANICAL_PLATE','OTHER')or c['confidence']not in ('HIGH','MEDIUM','LOW'):return False
  if type(c['statement'])!=str or not 0<len(c['statement'])<=1000:return False
 return True

def inventory(rows):
 result=pair_inventory(rows);claims=[];locations=[]
 for row in rows:
  for index,c in enumerate(row['plate_number_claims']):
   value=None
   if c['literal_index']<len(row['visible_literals']):value=row['visible_literals'][c['literal_index']]
   if row['view_status']!='COMPLETE':why='INCOMPLETE_PLATE_PAGE'
   elif row['botanical_specimen_visible']!='YES'or 'BOTANICAL_PLATE'not in row['content_types']:why='TARGET_SPECIMEN_PLATE_CONTEXT_REQUIRED'
   elif c['confidence']!='HIGH'or c['ordinal']!=1:why='TARGET_ORDINAL_ONE_HIGH_REQUIRED'
   elif value is None or value['confidence']!='HIGH'or value['basis']!='PRINTED_PUBLICATION'or value['role']!='PLATE_IDENTIFIER':why='TARGET_HIGH_PRINTED_ID_REQUIRED'
   else:
    raw=value['text'].strip();valid=False
    if c['context']=='ISOLATED_NUMBER_ON_BOTANICAL_PLATE':valid=raw in ('1','1.','I','I.')
    if c['context']=='EXPLICIT_PLATE_WORD':valid=re.fullmatch(r'(PLATE|PL)[.]?\s*(1|I)[.]?',raw,flags=re.ASCII|re.IGNORECASE)is not None
    why='ELIGIBLE_TARGET_PLATE_ONE_ONLY'if valid else'TARGET_LITERAL_CONTEXT_NOT_QUALIFIED'
   if why=='ELIGIBLE_TARGET_PLATE_ONE_ONLY':locations.append(row['PDF_page'])
   claims.append(dict(record_page=row['PDF_page'],claim_index=index,claim=c,source_literal=value,eligible=why=='ELIGIBLE_TARGET_PLATE_ONE_ONLY',reason=why))
 chosen=[x for x in result['pair_claims']if x['eligible']and x['claim']['image_page']in locations]
 chosen.sort(key=lambda x:(x['claim']['image_page'],x['claim']['name_page'],x['claim']['name_literal_index'],x['record_page'],x['claim_index']))
 result['pair_only_prediction_pass']=result['primary_prediction_pass']
 result['plate_number_claims']=claims
 result['eligible_target_claim_count']=len(locations)
 result['target_plate_image_pages']=sorted(set(locations))
 result['eligible_target_pair_count']=len(chosen)
 result['selected_target_pair']=chosen[0]if chosen else None
 result['primary_prediction_pass']=bool(chosen)if result['all_fixed_pages_complete']else None
 result['generic_pair_does_not_rescue_target_prediction']=True
 return result
