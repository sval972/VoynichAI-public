"""Separate iterative scalar check, list metadata derivation and manual DOI grammar."""
import json,string,ipaddress,re
from urllib.parse import urlparse
from tools.E928_io import CAP,TITLE
OMIT={'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
def distinct(rows):
 if len({k for k,v in rows})!=len(rows):raise ValueError('duplicate')
 return dict(rows)
def finite(x):raise ValueError('nonfinite')
def choose(v,cap):return v if type(v)==str and len(v)<=cap else dict(OMIT)
def titlekey(t):return ' '.join(t.split()).casefold()
def DOIvalid(s):
 if type(s)!=str or not 1<=len(s)<=128 or not s.startswith('10.'):return False
 slash=s.find('/',3)
 if slash<0:return False
 digits=s[3:slash];suffix=s[slash+1:];alpha=set(string.ascii_letters+string.digits)
 return 4<=len(digits)<=9 and all(c in '0123456789'for c in digits)and len(suffix)>0 and suffix[0]in alpha and all(c in alpha|set('._;()/:+-')for c in suffix)
def locator(s):
 if type(s)!=str or len(s)==0 or len(s)>2048 or not s.isascii():return None
 for c in s:
  if ord(c)<33 or ord(c)>126 or c in ('?','#','"',"'",'`','<','>','\\','{','}'):return None
 try:
  u=urlparse(s);host=u.hostname
  if not(s.startswith('http://')or s.startswith('https://'))or u.scheme not in ('http','https')or host is None or '.'not in host or u.username is not None or u.password is not None or u.port is not None or u.query or u.fragment:return None
  for part in host.split('.'):
   if re.fullmatch('[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',part)is None:return None
  try:ipaddress.ip_address(host);return None
  except ValueError:return s
 except(ValueError,TypeError):return None
def normalize(raw):
 if type(raw)!=bytes or len(raw)>CAP:raise ValueError('source cap')
 x=json.JSONDecoder(object_pairs_hook=distinct,parse_constant=finite).decode(raw.decode('utf-8','strict'));todo=[x]
 while todo:
  item=todo.pop()
  if type(item)==str and any(55296<=ord(c)<=57343 for c in item):raise ValueError('surrogate')
  if type(item)==list:todo.extend(item)
  if type(item)==dict:todo.extend(item.keys());todo.extend(item.values())
 if type(x)!=dict or x.get('status')!='ok'or x.get('message-type')!='work-list':raise ValueError('root')
 msg=x.get('message')
 if type(msg)!=dict:raise ValueError('message')
 total=msg.get('total-results');values=msg.get('items')
 if type(total)!=int or total<0 or type(values)!=list or len(values)>5 or total<len(values):raise ValueError('items')
 rows=[]
 for n in range(len(values)):
  v=values[n]
  if type(v)!=dict:raise ValueError('record')
  titles=v.get('title');known=type(titles)==list and 1<=len(titles)<=4
  if known:known=all(type(t)==str and 1<=len(t)<=2048 for t in titles)and sum(len(t)for t in titles)<=4096
  keys=[titlekey(t)for t in titles]if known else None;match=any(k==titlekey(TITLE)for k in keys)if known else None
  au=v.get('author');people=[];number=None
  if type(au)==list and len(au)<=100:
   number=len(au)
   for p in au[0:4]:
    name=None
    if type(p)==dict:
     name=p.get('name')
     if name is None:
      parts=[p.get('given',''),p.get('family','')]
      if all(type(t)==str for t in parts):name=' '.join(parts).strip()
    people.append(choose(name,256))
  issued=v.get('issued');date=issued.get('date-parts')if type(issued)==dict else None
  dateok=type(date)==list and len(date)==1 and type(date[0])==list and len(date[0])in (1,2,3)
  if dateok:dateok=all(type(k)==int and 0<=k<=9999 for k in date[0])
  url=locator(v.get('URL'))
  rows.append({'index':n,'raw_titles':titles if known else dict(OMIT),'derived_titles':keys,'title_assessable':known,'exact_title_match':match,'DOI':choose(v.get('DOI'),128),'DOI_eligible':DOIvalid(v.get('DOI')),'authors_first4':people,'author_count':number,'issued_date_parts':date if dateok else dict(OMIT),'type':choose(v.get('type'),64),'public_static_URL':url,'URL_field_status':'ELIGIBLE_LITERAL'if url is not None else'WHOLE_OMITTED_MISSING_UNSAFE_OR_LIMIT'})
 coverage=all(r['title_assessable']for r in rows);matching=[n for n in range(len(rows))if rows[n]['exact_title_match']is True];eligible=all(rows[n]['DOI_eligible']for n in matching);unique=[]
 for n in matching:
  if rows[n]['DOI_eligible']and rows[n]['DOI']not in unique:unique.append(rows[n]['DOI'])
 decision=None if coverage is False else(len(matching)>0 and eligible and len(unique)==1)
 changed=[]
 for key in ('authors_first4','author_count','issued_date_parts','type','public_static_URL'):
  if matching and any(rows[i][key]!=rows[matching[0]][key]for i in matching[1:]):changed.append(key)
 return {'total_results':total,'returned':len(rows),'records':rows,'target_derived_title':titlekey(TITLE),'all_titles_assessable':coverage,'matching_indices':matching,'first_matching_index':matching[0]if matching else None,'all_matching_DOIs_eligible':eligible,'unique_eligible_matching_DOI_literals':unique,'fields_differing_across_matching_rows':changed,'selected_index':matching[0]if decision is True else None,'prediction_pass':decision,'P1':'NOT_READY_TITLE_COVERAGE'if decision is None else'EXACT_TITLE_SINGLE_DOI_METADATA_POINTER'if decision else'NO_UNAMBIGUOUS_EXACT_TITLE_DOI_POINTER','metadata_not_paper_content_or_GT':True}
