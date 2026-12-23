"""Separate reference normalizer and chunked identity implementation; no producer import."""
from pathlib import Path
import json,hashlib,sys,re
from urllib.parse import urlparse
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
OMIT={'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
def choose(v,limit):
 if type(v)==str and len(v)<=limit and all(ord(c)<55296 or ord(c)>57343 for c in v):return v
 return dict(OMIT)
def distinct(entries):
 if len({k for k,v in entries})!=len(entries):raise ValueError('duplicate')
 return dict(entries)
def finite_refusal(value):raise ValueError('nonfinite')
def normalize(raw):
 if len(raw)>2097152:raise ValueError('oversize')
 root=json.JSONDecoder(object_pairs_hook=distinct,parse_constant=finite_refusal).decode(raw.decode('utf-8'))
 if type(root)!=dict:raise ValueError('root shape')
 if root.get('status')!='ok' or root.get('message-type')!='work-list':raise ValueError('status')
 msg=root.get('message')
 if type(msg)!=dict:raise ValueError('missing message')
 total=msg.get('total-results');values=msg.get('items')
 if type(total)!=int or total<0 or type(values)!=list or len(values)>20 or total<len(values):raise ValueError('shape')
 rows=[]
 for pos in range(len(values)):
  v=values[pos]
  if type(v)!=dict:raise ValueError('item')
  tt=v.get('title');titleok=type(tt)==list and len(tt)<=4
  if titleok:titleok=all(type(z)==str and all(not(55296<=ord(c)<=57343)for c in z)for z in tt)
  if titleok:titleok=sum(len(z)for z in tt)<=384
  hit=None
  if titleok:hit=any('voynich' in [w.casefold() for w in re.findall(r'\w+',t)]for t in tt)
  au=v.get('author');people=[];an=None
  if type(au)==list and len(au)<=100:
   an=len(au)
   for person in au[0:4]:
    name=None
    if type(person)==dict:
     name=person.get('name')
     if name is None:
      components=[person.get('given',''),person.get('family','')]
      if all(type(q)==str for q in components):name=' '.join(components).strip()
    people.append(choose(name,128))
  d=v.get('issued');part=d.get('date-parts')if type(d)==dict else None
  ok=type(part)==list and len(part)==1 and type(part[0])==list and len(part[0])in (1,2,3)
  if ok:ok=all(type(n)==int and n>=0 and n<=9999 for n in part[0])
  ll=v.get('link');ld=[];ln=None
  if type(ll)==list and len(ll)<=100:
   ln=len(ll)
   for link in ll[0:8]:
    if type(link)!=dict:ld.append(dict(OMIT));continue
    host=None
    try:host=urlparse(link.get('URL','')).hostname
    except (ValueError,TypeError,AttributeError):pass
    ld.append({'domain':choose(host,253),'MIME':choose(link.get('content-type'),64)})
  rows.append({'index':pos,'DOI':choose(v.get('DOI'),128),'titles':tt if titleok else dict(OMIT),'literal_Voynich_title':hit,'authors_first4':people,'author_count':an,'issued_date_parts':part if ok else dict(OMIT),'type':choose(v.get('type'),64),'link_first8':ld,'link_count':ln})
 return {'total_results':total,'returned':len(rows),'records':rows}
if __name__=='__main__':
 p=local(sys.argv[1]);h=hashlib.sha256();size=0;pieces=[]
 with p.open('rb')as f:
  while True:
   b=f.read(8191)
   if not b:break
   size+=len(b)
   if size>2097152:raise ValueError('cap')
   h.update(b);pieces.append(b)
 write(sys.argv[2],{'entity_bytes':size,'SHA256':h.hexdigest(),'metadata':normalize(b''.join(pieces))})
