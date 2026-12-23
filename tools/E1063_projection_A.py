"""Complete fixed Crossref whitelist, regex eligibility; no article-content admission."""
import json,re
from tools.E1000_frame_A import parse
FIELDS=['DOI','title','issued','type','author','URL'];AUTHOR=['given','family','name','ORCID','sequence']
def text(v,cap):assert type(v)is str and len(v)<=cap;return v
def inspect(raw,s):
 assert type(raw)is bytes and len(raw)<=s['body_cap'];obj=parse(raw);assert type(obj)is dict and obj.get('status')=='ok'and obj.get('message-type')=='work-list'and type(obj.get('message'))is dict;items=obj['message'].get('items');assert type(items)is list and len(items)<=20;records=[]
 for index,item in enumerate(items):
  assert type(item)is dict;r=dict(index=index,field_presence=[k for k in FIELDS if k in item],DOI=None,titles=None,issued_date_parts=None,type=None,authors=None,URL=None)
  for key,cap in [('DOI',512),('type',128),('URL',2048)]:
   if key in item:r[key]=text(item[key],cap)
  if 'title'in item:
   t=item['title'];assert type(t)is list and len(t)<=4;r['titles']=[text(v,4096)for v in t]
  if 'author'in item:
   a=item['author'];assert type(a)is list and len(a)<=50;names=[]
   for person in a:assert type(person)is dict;names.append({k:text(person[k],512)for k in AUTHOR if k in person})
   r['authors']=names
  if 'issued'in item:
   issued=item['issued'];assert type(issued)is dict
   if 'date-parts'in issued:
    d=issued['date-parts'];assert type(d)is list and len(d)<=4
    for parts in d:assert type(parts)is list and len(parts)<=3 and all(type(v)is int and abs(v)<=10**12 for v in parts)
    r['issued_date_parts']=d
  required=[r[k]for k in ['DOI','titles','type','URL']]
  eligible=None
  if all(v is not None for v in required):
   topic=any(re.search(r'(?<![A-Za-z])Voynich(?![A-Za-z])',title,re.I|re.ASCII)is not None for title in r['titles']);doi=re.fullmatch(r'10[.][0-9]{4,9}/[A-Za-z0-9._;()/:+\-]{1,480}',r['DOI'],re.ASCII)is not None
   eligible=topic and doi and r['type']in ['journal-article','proceedings-article','posted-content']and r['URL']=='https://doi.org/'+r['DOI']
  r['eligible_literal_pointer']=eligible;records.append(r)
 n=sum(r['eligible_literal_pointer']is True for r in records);unknown=sum(r['eligible_literal_pointer']is None for r in records);p=dict(status='COMPLETE_BOUNDED_METADATA_INVENTORY',records=records,item_count=len(records),eligible_count=n,unassessable_count=unknown,primary=True if n else None if unknown else False,article_content_unread=True)
 assert len(json.dumps(p,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii'))<=s['projection_cap'];return p
