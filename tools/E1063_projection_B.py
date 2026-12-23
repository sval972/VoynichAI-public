"""Separate whitelist traversal/manual ASCII/DOI tests; shares standard-library JSON."""
import json,string
from tools.E1000_frame_B import decode
def inspect(data,spec):
 if type(data)!=bytes or len(data)>spec['body_cap']:raise ValueError('BODY_BOUND')
 d=decode(data)
 if type(d)!=dict or d.get('status')!='ok'or d.get('message-type')!='work-list'or type(d.get('message'))!=dict:raise ValueError('TOP')
 rows=d['message'].get('items')
 if type(rows)!=list or len(rows)>20:raise ValueError('ROWS')
 def scalar(x,limit):
  if type(x)!=str or len(x)>limit:raise ValueError('FIELD')
  return x
 def literal_title(t):
  lowered=''.join(chr(ord(c)+32)if'A'<=c<='Z'else c for c in t);cursor=0
  while True:
   start=lowered.find('voynich',cursor)
   if start<0:return False
   end=start+7;cursor=start+1
   if(start==0 or lowered[start-1]not in string.ascii_letters)and(end==len(lowered)or lowered[end]not in string.ascii_letters):return True
 def literal_doi(v):
  head,slash,tail=v.partition('/');digits=head[3:]if head.startswith('10.')else'';allowed=set(string.ascii_letters+string.digits+'._;()/:+-')
  return slash=='/'and 4<=len(digits)<=9 and all(c in'0123456789'for c in digits)and 1<=len(tail)<=480 and all(c in allowed for c in tail)
 out=[];yes=missing=0
 for i in range(len(rows)):
  source=rows[i]
  if type(source)!=dict:raise ValueError('ROW')
  r={'index':i,'field_presence':[k for k in ['DOI','title','issued','type','author','URL']if k in source],'DOI':None,'titles':None,'issued_date_parts':None,'type':None,'authors':None,'URL':None}
  for k,limit in [('DOI',512),('type',128),('URL',2048)]:
   if k in source:r[k]=scalar(source[k],limit)
  if 'title'in source:
   value=source['title']
   if type(value)!=list or len(value)>4:raise ValueError('TITLES')
   r['titles']=list(map(lambda x:scalar(x,4096),value))
  if 'issued'in source:
   value=source['issued']
   if type(value)!=dict:raise ValueError('ISSUED')
   if 'date-parts'in value:
    parts=value['date-parts']
    if type(parts)!=list or len(parts)>4:raise ValueError('DATE')
    copied=[]
    for row in parts:
     if type(row)!=list or len(row)>3 or any(type(v)!=int or not -10**12<=v<=10**12 for v in row):raise ValueError('DATE_PART')
     copied.append(list(row))
    r['issued_date_parts']=copied
  if 'author'in source:
   value=source['author']
   if type(value)!=list or len(value)>50:raise ValueError('AUTHORS')
   copied=[]
   for person in value:
    if type(person)!=dict:raise ValueError('AUTHOR')
    selected={}
    for k in ['given','family','name','ORCID','sequence']:
     if k in person:selected[k]=scalar(person[k],512)
    copied.append(selected)
   r['authors']=copied
  eligibility=None
  if r['titles']is not None and r['DOI']is not None and r['type']is not None and r['URL']is not None:
   eligibility=any(literal_title(t)for t in r['titles'])and literal_doi(r['DOI'])and r['type']in ('journal-article','proceedings-article','posted-content')and r['URL']=='https://doi.org/'+r['DOI']
  r['eligible_literal_pointer']=eligibility;out.append(r)
  if eligibility is True:yes+=1
  if eligibility is None:missing+=1
 result={'status':'COMPLETE_BOUNDED_METADATA_INVENTORY','records':out,'item_count':len(out),'eligible_count':yes,'unassessable_count':missing,'primary':True if yes>0 else None if missing>0 else False,'article_content_unread':True}
 if len(json.dumps(result,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))>spec['projection_cap']:raise ValueError('WHOLE_PROJECTION_BOUND')
 return result
