"""Producer metadata/schema/matching; raw source remains unchanged."""
import json,re,ipaddress
from urllib.parse import urlsplit
from tools.E928_io import CAP,TITLE
OMIT={'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
def pairs(rows):
 d={}
 for k,v in rows:
  if k in d:raise ValueError('duplicateJSON')
  d[k]=v
 return d
def scalar(x):
 if type(x)is str and any(0xd800<=ord(c)<=0xdfff for c in x):raise ValueError('surrogate')
 if type(x)is list:
  for v in x:scalar(v)
 if type(x)is dict:
  for k,v in x.items():scalar(k);scalar(v)
def bounded(v,n):return v if type(v)is str and len(v)<=n else dict(OMIT)
def normalized(t):return ' '.join(t.split()).casefold()
def public_url(raw):
 if type(raw)is not str or not 0<len(raw)<=2048 or not raw.isascii()or any(ord(c)<33 or ord(c)>126 or c in '?#\"\x27`<>\\{}'for c in raw):return None
 try:
  u=urlsplit(raw);h=u.hostname
  if u.scheme not in ['http','https']or not raw.startswith(u.scheme+'://')or h is None or '.'not in h or u.username is not None or u.password is not None or u.port is not None or u.query or u.fragment:return None
  if any(not re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',x)for x in h.split('.')):return None
  try:ipaddress.ip_address(h);return None
  except ValueError:return raw
 except(ValueError,TypeError):return None
def doi_ok(v):return type(v)is str and 0<len(v)<=128 and re.fullmatch(r'10\.[0-9]{4,9}/[A-Za-z0-9][A-Za-z0-9._;()/:+-]*',v,re.ASCII)is not None
def normalize(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('entitycap')
 x=json.loads(raw.decode('utf8','strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite')));scalar(x)
 if type(x)is not dict or x.get('status')!='ok'or x.get('message-type')!='work-list':raise ValueError('root')
 m=x.get('message')
 if type(m)is not dict or type(m.get('total-results'))is not int or m['total-results']<0:raise ValueError('message')
 items=m.get('items')
 if type(items)is not list or len(items)>5 or len(items)>m['total-results']:raise ValueError('items')
 records=[]
 for i,row in enumerate(items):
  if type(row)is not dict:raise ValueError('row')
  titles=row.get('title');ok=type(titles)is list and 1<=len(titles)<=4 and all(type(t)is str and 0<len(t)<=2048 for t in titles)and sum(map(len,titles))<=4096
  derived=[normalized(t)for t in titles]if ok else None;match=normalized(TITLE)in derived if ok else None
  authors=row.get('author');names=[];count=None
  if type(authors)is list and len(authors)<=100:
   count=len(authors)
   for person in authors[:4]:
    name=None
    if type(person)is dict:
     name=person.get('name')
     if name is None:
      g=person.get('given','');f=person.get('family','');name=(g+' '+f).strip()if type(g)is str and type(f)is str else None
    names.append(bounded(name,256))
  issued=row.get('issued');parts=issued.get('date-parts')if type(issued)is dict else None
  dateok=type(parts)is list and len(parts)==1 and type(parts[0])is list and 1<=len(parts[0])<=3 and all(type(n)is int and 0<=n<=9999 for n in parts[0])
  rawurl=row.get('URL');url=public_url(rawurl);d=row.get('DOI')
  records.append(dict(index=i,raw_titles=titles if ok else dict(OMIT),derived_titles=derived,title_assessable=ok,exact_title_match=match,DOI=bounded(d,128),DOI_eligible=doi_ok(d),authors_first4=names,author_count=count,issued_date_parts=parts if dateok else dict(OMIT),type=bounded(row.get('type'),64),public_static_URL=url,URL_field_status='ELIGIBLE_LITERAL'if url is not None else'WHOLE_OMITTED_MISSING_UNSAFE_OR_LIMIT'))
 allknown=all(r['title_assessable']for r in records);matches=[r['index']for r in records if r['exact_title_match']is True];eligible=all(records[n]['DOI_eligible']for n in matches);unique=[]
 for n in matches:
  d=records[n]['DOI']
  if records[n]['DOI_eligible']and d not in unique:unique.append(d)
 pred=None if not allknown else bool(matches and eligible and len(unique)==1)
 differences=[]
 for field in ['authors_first4','author_count','issued_date_parts','type','public_static_URL']:
  if matches and any(records[n][field]!=records[matches[0]][field]for n in matches[1:]):differences.append(field)
 return dict(total_results=m['total-results'],returned=len(records),records=records,target_derived_title=normalized(TITLE),all_titles_assessable=allknown,matching_indices=matches,first_matching_index=matches[0]if matches else None,all_matching_DOIs_eligible=eligible,unique_eligible_matching_DOI_literals=unique,fields_differing_across_matching_rows=differences,selected_index=matches[0]if pred is True else None,prediction_pass=pred,
  P1='NOT_READY_TITLE_COVERAGE'if pred is None else'EXACT_TITLE_SINGLE_DOI_METADATA_POINTER'if pred else'NO_UNAMBIGUOUS_EXACT_TITLE_DOI_POINTER',metadata_not_paper_content_or_GT=True)
