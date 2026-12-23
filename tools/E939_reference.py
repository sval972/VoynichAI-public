"""B: separate JSON/schema/field loops, iterative tree and manual DOI grammar."""
import json,math,ipaddress
from urllib.parse import urlsplit
from tools.E939_io import CAP,TITLE
def omitted():return dict(omitted='MISSING_TYPE_UNSAFE_OR_SCALAR_LIMIT')
def bounded(value,limit):return value if type(value)==str and len(value)>0 and len(value)<=limit else omitted()
def normalized(text):return ''.join(c for c in text if not c.isspace()).casefold()
def doi_ok(value):
 if type(value)!=str or not 1<=len(value)<=128 or not value.startswith('10.'):return False
 pos=value.find('/')
 if pos==-1:return False
 digits=value[3:pos];suffix=value[pos+1:];alnum='abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
 return 4<=len(digits)<=9 and all(c in '0123456789'for c in digits)and bool(suffix)and suffix[0]in alnum and all(c in alnum+'._;()/:+-'for c in suffix)
def public_url(value):
 if type(value)!=str or len(value)==0 or len(value)>2048:return None
 if any(ord(c)<33 or ord(c)>126 or c in '?%#\"\x27`<>\\{}'for c in value):return None
 try:
  uri=urlsplit(value);host=uri.hostname
  if uri.scheme not in ('https','http')or value[:len(uri.scheme)+3]!=uri.scheme+'://'or host is None or '.'not in host or uri.username is not None or uri.password is not None or uri.port is not None or uri.query!=''or uri.fragment!='':return None
  letters='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
  for label in host.split('.'):
   if not 1<=len(label)<=63 or label[0]not in letters or label[-1]not in letters or any(c not in letters+'-'for c in label):return None
  try:ipaddress.ip_address(host)
  except ValueError:return value
  return None
 except(ValueError,TypeError):return None
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('dupe')
  d[k]=v
 return d
def normalize(raw):
 if type(raw)!=bytes or len(raw)>CAP:raise ValueError('size')
 obj=json.loads(raw.decode('utf8'),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in()).throw(ValueError('finite')));todo=[(obj,0)];nodes=0
 while todo:
  value,depth=todo.pop();nodes+=1
  if nodes>10000 or depth>16 or type(value)not in (dict,list,str,int,float,bool,type(None)):raise ValueError('tree')
  if type(value)==str and any(55296<=ord(c)<=57343 for c in value):raise ValueError('surrogate')
  if type(value)==float and not math.isfinite(value):raise ValueError('finite')
  if type(value)==list:todo.extend((x,depth+1)for x in value)
  if type(value)==dict:
   for k,v in value.items():todo.append((k,depth+1));todo.append((v,depth+1))
 if type(obj)!=dict or obj.get('status')!='ok'or obj.get('message-type')!='work-list':raise ValueError('response')
 m=obj.get('message')
 if type(m)!=dict or type(m.get('total-results'))!=int or m['total-results']<0 or type(m.get('items'))!=list or len(m['items'])>1 or len(m['items'])>m['total-results']:raise ValueError('worklist')
 rows=[]
 for value in m['items']:
  if type(value)!=dict:raise ValueError('item')
  titles=value.get('title');known=type(titles)==list and len(titles)==1 and type(titles[0])==str and 1<=len(titles[0])<=2048;canonical=normalized(titles[0])if known else None;matches=canonical==normalized(TITLE)if known else None;doi=value.get('DOI');eligible=doi_ok(doi)
  people=value.get('author');display=[];number=None
  if type(people)==list and len(people)<=100:
   number=len(people)
   for i in range(min(4,len(people))):
    person=people[i];name=None
    if type(person)==dict:
     if person.get('name')is not None:name=person['name']
     else:
      a=person.get('given','');b=person.get('family','')
      if type(a)==str and type(b)==str:name=(a+' '+b).strip()
    display.append(bounded(name,256))
  else:display=omitted()
  venue=value.get('container-title');good=type(venue)==list and len(venue)<=8
  if good:
   for item in venue:
    if type(item)!=str or len(item)>512:good=False
  dates={}
  for field in ('created','issued','published','published-online','published-print'):
   if field in value:
    encoded=json.dumps(value[field],sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False);dates[field]=value[field]if len(encoded)<=4096 else omitted()
   else:dates[field]=omitted()
  url=public_url(value.get('URL'));rows.append(dict(raw_titles=titles if known else omitted(),derived_title=canonical,title_assessable=known,target_title_match=matches,DOI=bounded(doi,128),DOI_eligible=eligible,derived_DOI_URL='https://doi.org/'+doi if eligible else None,authors_first4=display,author_count=number,container_title=venue if good else omitted(),date_fields_by_source_role=dates,type=bounded(value.get('type'),64),public_static_URL=url,URL_field_status='ELIGIBLE_LITERAL'if url is not None else'WHOLE_OMITTED_MISSING_UNSAFE_OR_LIMIT'))
 if rows and rows[0]['title_assessable']is False:pred=None
 else:pred=bool(len(rows)==1 and rows[0]['target_title_match']is True and rows[0]['DOI_eligible']is True)
 return dict(total_results=m['total-results'],returned=len(rows),records=rows,target_query_key_literal=TITLE,target_derived_title=normalized(TITLE),title_comparison='REMOVE_UNICODE_WHITESPACE_AND_CASEFOLD_ONLY',JSON_nodes_checked=nodes,prediction_pass=pred,P1='NOT_READY_TARGET_TITLE'if pred is None else'TARGET_TITLE_DOI_METADATA_POINTER'if pred else'NO_VALID_TARGET_TOP_RECORD_POINTER',catalogue_not_original_paper_identity_GT_or_TRAIN_admission=True)
