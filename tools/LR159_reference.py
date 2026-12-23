import json,re
from urllib.parse import quote_plus
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
PAIRS=[('q','title:("botanical magazine") AND creator:(Curtis) AND year:1787 AND mediatype:texts')]
PAIRS.extend(('fl[]',x) for x in ('identifier','title','creator','year','date','volume','collection','mediatype'));PAIRS.extend([('sort[]','identifier asc'),('rows','5'),('page','1'),('output','json')])
EXPECTED=('https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(a)+'='+quote_plus(b) for a,b in PAIRS),)
def entity_ready(r,b,i):
 if type(i)!=int or i!=0 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>512*1024:return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[0] or r.get('resolved_url')!=EXPECTED[0] or r.get('error')is not None or r.get('content_type') not in ('application/json','application/vnd.github+json'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def textlist(value):
 if isinstance(value,str):items=[value]
 elif isinstance(value,list):items=value
 else:return None
 if len(items)>10 or any(not isinstance(s,str) or len(s)>512 for s in items):return None
 if sum(len(s) for s in items)>2048:return None
 return items
def field(v):return 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT' if len(json.dumps(v,separators=(',',':'),ensure_ascii=True,allow_nan=False))>4096 else v
def inspect(x,i):
 bad=dict(ready=False,reason='CATALOGUE_SCHEMA_NOT_READY',projection=None)
 if i!=0 or not isinstance(x,dict):return bad
 h=x.get('responseHeader');r=x.get('response')
 if not isinstance(h,dict) or type(h.get('status'))!=int or h['status']!=0 or not isinstance(r,dict):return bad
 total=r.get('numFound');start=r.get('start');records=r.get('docs')
 if type(total)!=int or total<0 or type(start)!=int or start!=0 or not isinstance(records,list) or len(records)>5 or total<len(records):return bad
 rows=[];eligible=[];chosen=None;first='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';rest=first+'_.-'
 for k,v in enumerate(records):
  if not isinstance(v,dict):rows.append(dict(index=k,identifier=None,reason='NOT_OBJECT',metadata='UNKNOWN_RAW_PRESERVED_NONOBJECT'));continue
  ident=v.get('identifier');title=textlist(v.get('title'));creator=textlist(v.get('creator'));yr=v.get('year')
  if not isinstance(ident,str) or not 1<=len(ident)<=100 or ident[0] not in first or any(c not in rest for c in ident):label='UNSAFE_IDENTIFIER'
  elif v.get('mediatype')!='texts':label='MEDIATYPE_NOT_TEXTS'
  elif not(type(yr)==int and yr==1787 or type(yr)==str and yr=='1787'):label='YEAR_NOT_EXPLICIT_1787'
  elif title is None or not any(re.search('(?i)\\bbotanical\\s+magazine\\b',t)is not None for t in title):label='TITLE_NOT_QUALIFIED'
  elif creator is None or not any(re.search('(?i)\\bCurtis\\b',t)is not None for t in creator):label='CREATOR_NOT_QUALIFIED'
  elif ident in eligible:label='DUPLICATE_IDENTIFIER'
  else:
   eligible.append(ident)
   if chosen is None:chosen=ident;label='SELECTED'
   else:label='ELIGIBLE_NOT_SELECTED'
  meta={f:field(v.get(f)) for f in ('title','creator','year','date','volume','collection','mediatype')};rows.append(dict(index=k,identifier=ident,reason=label,metadata=meta))
 return dict(ready=True,reason='CATALOGUE_METADATA_ONLY',projection=dict(numFound_source_assertion=total,start=0,returned_records=rows,selected_identifier=chosen,eligible_unique_identifiers=len(eligible),echoed_parameters=field(h.get('params')),selection_first_returned_eligible_not_verified_volume_or_global_first=True,book_files_images_plant_labels_terms_training_overlap_and_model_unverified=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(check_scalars(decode(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
