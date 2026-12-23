import re,json
from urllib.parse import urlencode
from tools.E781_contract import strict_json
from tools.E844_io import scalar
QUERY='title:("botanical magazine") AND creator:(Curtis) AND year:1787 AND mediatype:texts'
FIELDS=['identifier','title','creator','year','date','volume','collection','mediatype']
URLS=['https://archive.org/advancedsearch.php?'+urlencode([('q',QUERY)]+[('fl[]',f) for f in FIELDS]+[('sort[]','identifier asc'),('rows','5'),('page','1'),('output','json')])];CAP=524288
HEADERS={'User-Agent':'VoynichAI bounded botanical plate catalogue research','Accept':'application/json','Accept-Encoding':'identity'}
def plan(v):
 expected=dict(URLs=URLS,max_GETs=1,per_entity_cap=CAP,total_entity_cap=CAP,no_redirect_retry_or_substitution=True,single_metadata_request_only=True)
 if v!=expected or any(type(v[k])is not int for k in ['max_GETs','per_entity_cap','total_entity_cap']) or v['no_redirect_retry_or_substitution']is not True or v['single_metadata_request_only']is not True:raise ValueError('exact one-query plan')
 return True
def entity_ready(r,b,index):
 if type(index)is not int or index!=0 or type(r)is not dict or type(b)is not bytes or len(b)>CAP:return False
 if type(r.get('status'))is not int or r['status']!=200 or r.get('url')!=URLS[0] or r.get('resolved_url')!=URLS[0] or r.get('content_type') not in ['application/json','application/vnd.github+json'] or r.get('error')is not None:return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def texts(v):
 a=[v] if type(v)is str else v
 return a if type(a)is list and len(a)<=10 and all(type(s)is str and len(s)<=512 for s in a) and sum(map(len,a))<=2048 else None
def bounded(v):return v if len(json.dumps(v,ensure_ascii=True,allow_nan=False,separators=(',',':')))<=4096 else 'UNKNOWN_RAW_PRESERVED_FIELD_LIMIT'
def inspect(x,i):
 bad=dict(ready=False,reason='CATALOGUE_SCHEMA_NOT_READY',projection=None)
 if i!=0 or type(x)is not dict:return bad
 h=x.get('responseHeader');r=x.get('response')
 if type(h)is not dict or type(h.get('status'))is not int or h['status']!=0 or type(r)is not dict:return bad
 n=r.get('numFound');start=r.get('start');docs=r.get('docs')
 if type(n)is not int or n<0 or type(start)is not int or start!=0 or type(docs)is not list or len(docs)>5 or n<len(docs):return bad
 out=[];seen=[];selected=None
 for j,v in enumerate(docs):
  if type(v)is not dict:out.append(dict(index=j,identifier=None,reason='NOT_OBJECT',metadata='UNKNOWN_RAW_PRESERVED_NONOBJECT'));continue
  ident=v.get('identifier');title=texts(v.get('title'));creator=texts(v.get('creator'));year=v.get('year')
  if type(ident)is not str or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,99}',ident)is None:reason='UNSAFE_IDENTIFIER'
  elif v.get('mediatype')!='texts':reason='MEDIATYPE_NOT_TEXTS'
  elif not(type(year)is int and year==1787 or type(year)is str and year=='1787'):reason='YEAR_NOT_EXPLICIT_1787'
  elif title is None or not any(re.search(r'\bbotanical\s+magazine\b',s,re.I) for s in title):reason='TITLE_NOT_QUALIFIED'
  elif creator is None or not any(re.search(r'\bCurtis\b',s,re.I) for s in creator):reason='CREATOR_NOT_QUALIFIED'
  elif ident in seen:reason='DUPLICATE_IDENTIFIER'
  else:
   seen.append(ident);reason='SELECTED' if selected is None else 'ELIGIBLE_NOT_SELECTED'
   if selected is None:selected=ident
  metadata={k:bounded(v.get(k)) for k in FIELDS if k!='identifier'};out.append(dict(index=j,identifier=ident,reason=reason,metadata=metadata))
 return dict(ready=True,reason='CATALOGUE_METADATA_ONLY',projection=dict(numFound_source_assertion=n,start=0,returned_records=out,selected_identifier=selected,eligible_unique_identifiers=len(seen),echoed_parameters=bounded(h.get('params')),selection_first_returned_eligible_not_verified_volume_or_global_first=True,book_files_images_plant_labels_terms_training_overlap_and_model_unverified=True))
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:return inspect(scalar(strict_json(b)),i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='STRICT_JSON_NOT_READY',projection=None)
