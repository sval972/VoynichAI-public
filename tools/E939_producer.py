"""A: strict JSON/recursive tree, regex DOI, explicit bounded metadata fields."""
import json,re,math,ipaddress
from urllib.parse import urlsplit
from tools.E939_io import CAP,TITLE
OMIT={'omitted':'MISSING_TYPE_UNSAFE_OR_SCALAR_LIMIT'}
def pairs(rows):
 out={}
 for key,value in rows:
  if key in out:raise ValueError('duplicate')
  out[key]=value
 return out
def bounded(value,cap):return value if type(value)is str and 0<len(value)<=cap else dict(OMIT)
def normalized(text):return re.sub(r'\s+','',text).casefold()
def doi_ok(value):return type(value)is str and 0<len(value)<=128 and re.fullmatch(r'10\.[0-9]{4,9}/[A-Za-z0-9][A-Za-z0-9._;()/:+-]*',value,re.ASCII)is not None
def public_url(raw):
 if type(raw)is not str or not 0<len(raw)<=2048 or not raw.isascii()or any(ord(c)<33 or ord(c)>126 or c in '?#%\"\x27`<>\\{}'for c in raw):return None
 try:
  u=urlsplit(raw);host=u.hostname
  if u.scheme not in ['http','https']or not raw.startswith(u.scheme+'://')or host is None or '.'not in host or u.username is not None or u.password is not None or u.port is not None or u.query or u.fragment:return None
  if any(not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',x)for x in host.split('.')):return None
  try:ipaddress.ip_address(host);return None
  except ValueError:return raw
 except(ValueError,TypeError):return None
def normalize(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('cap')
 root=json.loads(raw.decode('utf8','strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in()).throw(ValueError('nonfinite')));count=0
 def tree(value,depth):
  nonlocal count
  count+=1
  if count>10000 or depth>16 or type(value)not in [dict,list,str,int,float,bool,type(None)]:raise ValueError('tree')
  if type(value)is str and any(0xd800<=ord(c)<=0xdfff for c in value):raise ValueError('scalar')
  if type(value)is float and not math.isfinite(value):raise ValueError('finite')
  if type(value)is dict:
   for k,v in value.items():tree(k,depth+1);tree(v,depth+1)
  elif type(value)is list:
   for v in value:tree(v,depth+1)
 tree(root,0)
 if type(root)is not dict or root.get('status')!='ok'or root.get('message-type')!='work-list':raise ValueError('root')
 message=root.get('message')
 if type(message)is not dict or type(message.get('total-results'))is not int or message['total-results']<0:raise ValueError('message')
 items=message.get('items')
 if type(items)is not list or len(items)>1 or len(items)>message['total-results']:raise ValueError('items')
 records=[]
 for row in items:
  if type(row)is not dict:raise ValueError('record')
  titles=row.get('title');ok=type(titles)is list and len(titles)==1 and type(titles[0])is str and 0<len(titles[0])<=2048;derived=normalized(titles[0])if ok else None;match=derived==normalized(TITLE)if ok else None;d=row.get('DOI');eligible=doi_ok(d)
  authors=row.get('author');names=[];author_count=None
  if type(authors)is list and len(authors)<=100:
   author_count=len(authors)
   for person in authors[:4]:
    value=None
    if type(person)is dict:
     value=person.get('name')
     if value is None:
      given=person.get('given','');family=person.get('family','');value=(given+' '+family).strip()if type(given)is str and type(family)is str else None
    names.append(bounded(value,256))
  else:names=dict(OMIT)
  container=row.get('container-title');container_ok=type(container)is list and len(container)<=8 and all(type(x)is str and len(x)<=512 for x in container)
  dates={}
  for field in ['created','issued','published','published-online','published-print']:
   value=row.get(field);dates[field]=value if field in row and len(json.dumps(value,ensure_ascii=False,separators=(',',':'),sort_keys=True,allow_nan=False))<=4096 else dict(OMIT)
  url=public_url(row.get('URL'));records.append(dict(raw_titles=titles if ok else dict(OMIT),derived_title=derived,title_assessable=ok,target_title_match=match,DOI=bounded(d,128),DOI_eligible=eligible,derived_DOI_URL='https://doi.org/'+d if eligible else None,authors_first4=names,author_count=author_count,container_title=container if container_ok else dict(OMIT),date_fields_by_source_role=dates,type=bounded(row.get('type'),64),public_static_URL=url,URL_field_status='ELIGIBLE_LITERAL'if url is not None else'WHOLE_OMITTED_MISSING_UNSAFE_OR_LIMIT'))
 assessable=not records or records[0]['title_assessable'];pred=None if not assessable else bool(records and records[0]['target_title_match']and records[0]['DOI_eligible'])
 return dict(total_results=message['total-results'],returned=len(records),records=records,target_query_key_literal=TITLE,target_derived_title=normalized(TITLE),title_comparison='REMOVE_UNICODE_WHITESPACE_AND_CASEFOLD_ONLY',JSON_nodes_checked=count,prediction_pass=pred,P1='NOT_READY_TARGET_TITLE'if pred is None else'TARGET_TITLE_DOI_METADATA_POINTER'if pred else'NO_VALID_TARGET_TOP_RECORD_POINTER',catalogue_not_original_paper_identity_GT_or_TRAIN_admission=True)
