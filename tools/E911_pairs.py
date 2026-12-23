"""Interpretation A: explicit source link and locator references, no image inference."""
PAGES=list(range(25,33));EXT={'botanical_specimen_visible','incidental_graphic_visible','pair_claims','documented_locators'}
BASE={'PDF_page','view_status','printed_page_labels','content_types','visible_literals','plate_or_plant_image_visible','plant_label_visible','observations','inferences','unknowns'}
PK={'image_page','name_page','name_literal_index','image_plate_literal_index','name_plate_literal_index','link_basis','confidence','statement'}
LK={'literal_index','target_kind','target_literal','confidence','interpretation_note'}
def integer(v):return type(v)is int and 0<=v<=2048
def base_extension(v):
 if set(v)!=BASE|EXT:raise ValueError('extended observation keys')
 if any(v[k]not in ['YES','NO','UNKNOWN']for k in ['botanical_specimen_visible','incidental_graphic_visible']):raise ValueError('explicit visibility')
 for k in ['observations','inferences','unknowns']:
  if len(v[k])>16 or any(len(s)>1000 for s in v[k]):raise ValueError('note cap')
 if len(v['printed_page_labels'])>32:raise ValueError('page label cap')
 for lit in v['visible_literals']:
  if lit['role']in ['PLANT_LABEL','PLATE_IDENTIFIER','CONTENTS_LOCATOR','SECTION_HEADING']and len(lit['text'])>256:raise ValueError('short literal cap')
 if type(v['pair_claims'])is not list or len(v['pair_claims'])>16 or type(v['documented_locators'])is not list or len(v['documented_locators'])>8:raise ValueError('claim cap')
 for c in v['pair_claims']:
  if type(c)is not dict or set(c)!=PK or any(not integer(c[k])for k in ['image_page','name_page','name_literal_index']):raise ValueError('pair keys/ref')
  if any(c[k]is not None and not integer(c[k])for k in ['image_plate_literal_index','name_plate_literal_index']):raise ValueError('plate ref')
  if c['link_basis']not in ['SAME_FRAME_PRINTED_CAPTION','EXACT_SHARED_PRINTED_PLATE_IDENTIFIER']or c['confidence']not in ['HIGH','MEDIUM','LOW']or type(c['statement'])is not str or not 1<=len(c['statement'])<=1000:raise ValueError('pair evidence')
 for c in v['documented_locators']:
  if type(c)is not dict or set(c)!=LK or not integer(c['literal_index'])or c['target_kind']not in ['PRINTED_PAGE','PRINTED_PLATE','SECTION','OTHER']or c['confidence']not in ['HIGH','MEDIUM','LOW']:raise ValueError('locator ref')
  if type(c['target_literal'])is not str or not 1<=len(c['target_literal'])<=256 or type(c['interpretation_note'])is not str or not 1<=len(c['interpretation_note'])<=1000:raise ValueError('locator text')
 return True
def literal(rows,page,index,role):
 if page not in rows or index is None or index>=len(rows[page]['visible_literals']):return None
 x=rows[page]['visible_literals'][index]
 return x if x['role']==role and x['confidence']=='HIGH'and x['basis']=='PRINTED_PUBLICATION'else None
def pair_inventory(rows):
 for r in rows:extension(r)
 by={r['PDF_page']:r for r in rows};pairs=[];locators=[];seen=set()
 for row in rows:
  pg=row['PDF_page']
  for ci,c in enumerate(row['pair_claims']):
   ip,np=c['image_page'],c['name_page'];name=None
   if row['view_status']!='COMPLETE' or any(p not in PAGES or p not in by or p>pg or by[p]['view_status']!='COMPLETE'for p in [ip,np]):reason='INCOMPLETE_OUTSIDE_OR_FUTURE_REFERENCE'
   elif c['confidence']!='HIGH':reason='LINK_CONFIDENCE_NOT_HIGH'
   elif by[ip]['botanical_specimen_visible']!='YES':reason='SPECIMEN_NOT_CONFIRMED'
   elif by[np]['plant_label_visible']!='YES':reason='PLANT_LABEL_PRESENCE_NOT_CONFIRMED'
   else:
    name=literal(by,np,c['name_literal_index'],'PLANT_LABEL')
    if name is None:reason='NAME_LITERAL_NOT_HIGH_PRINTED_LABEL'
    elif c['link_basis']=='SAME_FRAME_PRINTED_CAPTION':
     reason='ELIGIBLE_SOURCE_PAIR_ONLY'if ip==np and c['image_plate_literal_index']is None and c['name_plate_literal_index']is None else'SAME_FRAME_CAPTION_REFERENCE_NOT_QUALIFIED'
    else:
     one=literal(by,ip,c['image_plate_literal_index'],'PLATE_IDENTIFIER');two=literal(by,np,c['name_plate_literal_index'],'PLATE_IDENTIFIER')
     reason='ELIGIBLE_SOURCE_PAIR_ONLY'if one is not None and two is not None and one['text']==two['text']else'EXACT_SHARED_HIGH_PRINTED_PLATE_ID_REQUIRED'
   key=(ip,np,c['name_literal_index'])
   if reason=='ELIGIBLE_SOURCE_PAIR_ONLY':
    if key in seen:reason='DUPLICATE_LINK_RETAINED'
    else:seen.add(key)
   pairs.append(dict(record_page=pg,claim_index=ci,claim=c,eligible=reason=='ELIGIBLE_SOURCE_PAIR_ONLY',reason=reason,name_literal=name))
  for ci,c in enumerate(row['documented_locators']):
   idx=c['literal_index'];x=row['visible_literals'][idx]if idx<len(row['visible_literals'])else None
   if row['view_status']!='COMPLETE':reason='INCOMPLETE_PAGE'
   elif c['confidence']!='HIGH'or c['target_kind']=='OTHER':reason='LOCATOR_CLAIM_NOT_QUALIFIED'
   elif x is None or x['role']not in ['CONTENTS_LOCATOR','SECTION_HEADING']or x['basis']!='PRINTED_PUBLICATION'or x['confidence']!='HIGH':reason='LOCATOR_LITERAL_NOT_HIGH_PRINTED'
   elif c['target_literal']not in x['text']:reason='TARGET_NOT_LITERAL_SUBSTRING'
   else:reason='ELIGIBLE_DOCUMENTED_LOCATOR_ONLY'
   locators.append(dict(record_page=pg,claim_index=ci,claim=c,eligible=reason=='ELIGIBLE_DOCUMENTED_LOCATOR_ONLY',reason=reason,source_literal=x))
 ep=sorted([c for c in pairs if c['eligible']],key=lambda r:(r['claim']['image_page'],r['claim']['name_page'],r['claim']['name_literal_index'],r['record_page'],r['claim_index']))
 el=sorted([c for c in locators if c['eligible']],key=lambda r:(r['record_page'],r['claim']['literal_index'],r['claim_index']))
 complete=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'];all_complete=complete==PAGES and len(rows)==8
 return dict(complete_pages=complete,all_fixed_pages_complete=all_complete,
  botanical_specimen_pages=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'and r['botanical_specimen_visible']=='YES'],
  incidental_graphic_pages=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'and r['incidental_graphic_visible']=='YES'],
  plant_label_presence_pages=[r['PDF_page']for r in rows if r['view_status']=='COMPLETE'and r['plant_label_visible']=='YES'],
  pair_claims=pairs,eligible_pair_count=len(ep),selected_pair=ep[0]if ep else None,
  locator_claims=locators,eligible_locator_count=len(el),selected_locator=el[0]if el else None,
  primary_prediction_pass=bool(ep)if all_complete else None,locator_does_not_rescue_prediction=True,
  source_pair_only_no_extraction_model_biological_native_or_XMLalignment_admission=True)

# New independently qualified target layer; generic links above stay separate.
import re
NK={'literal_index','ordinal','context','confidence','statement'}
def extension(v):
 if set(v)!=BASE|EXT|{'plate_number_claims'}:raise ValueError('plate evidence keys')
 base_extension({k:v[k]for k in BASE|EXT})
 if type(v['plate_number_claims'])is not list or len(v['plate_number_claims'])>8:raise ValueError('plate claims cap')
 for c in v['plate_number_claims']:
  if type(c)is not dict or set(c)!=NK or not integer(c['literal_index'])or not integer(c['ordinal']):raise ValueError('plate refs')
  if c['context']not in ['EXPLICIT_PLATE_WORD','ISOLATED_NUMBER_ON_BOTANICAL_PLATE','OTHER']or c['confidence']not in ['HIGH','MEDIUM','LOW']or type(c['statement'])is not str or not 1<=len(c['statement'])<=1000:raise ValueError('plate context')
 return True

def inventory(rows):
 inv=pair_inventory(rows);targets=[]
 for r in rows:
  for idx,c in enumerate(r['plate_number_claims']):
   li=c['literal_index'];x=r['visible_literals'][li]if li<len(r['visible_literals'])else None
   if r['view_status']!='COMPLETE':reason='INCOMPLETE_PLATE_PAGE'
   elif r['botanical_specimen_visible']!='YES'or 'BOTANICAL_PLATE'not in r['content_types']:reason='TARGET_SPECIMEN_PLATE_CONTEXT_REQUIRED'
   elif c['ordinal']!=1 or c['confidence']!='HIGH':reason='TARGET_ORDINAL_ONE_HIGH_REQUIRED'
   elif x is None or x['role']!='PLATE_IDENTIFIER'or x['confidence']!='HIGH'or x['basis']!='PRINTED_PUBLICATION':reason='TARGET_HIGH_PRINTED_ID_REQUIRED'
   else:
    text=x['text'].strip();okay=False
    if c['context']=='EXPLICIT_PLATE_WORD':okay=re.fullmatch(r'(?:PLATE|PL)\.?\s*(?:1|I)\.?',text,re.I|re.ASCII)is not None
    elif c['context']=='ISOLATED_NUMBER_ON_BOTANICAL_PLATE':okay=re.fullmatch(r'(?:1|I)\.?',text,re.ASCII)is not None
    reason='ELIGIBLE_TARGET_PLATE_ONE_ONLY'if okay else'TARGET_LITERAL_CONTEXT_NOT_QUALIFIED'
   targets.append(dict(record_page=r['PDF_page'],claim_index=idx,claim=c,source_literal=x,eligible=reason=='ELIGIBLE_TARGET_PLATE_ONE_ONLY',reason=reason))
 eligible=[t for t in targets if t['eligible']];pages={t['record_page']for t in eligible}
 pairs=sorted([p for p in inv['pair_claims']if p['eligible']and p['claim']['image_page']in pages],key=lambda p:(p['claim']['image_page'],p['claim']['name_page'],p['claim']['name_literal_index'],p['record_page'],p['claim_index']))
 inv.update(pair_only_prediction_pass=inv['primary_prediction_pass'],plate_number_claims=targets,
  eligible_target_claim_count=len(eligible),target_plate_image_pages=sorted(pages),eligible_target_pair_count=len(pairs),
  selected_target_pair=pairs[0]if pairs else None,primary_prediction_pass=bool(pairs)if inv['all_fixed_pages_complete']else None,
  generic_pair_does_not_rescue_target_prediction=True)
 return inv
