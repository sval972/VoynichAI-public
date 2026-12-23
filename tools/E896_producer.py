"""Independent producer normalization, strict bounded JSON, no HTTP."""
from pathlib import Path
import sys,json,re,hashlib
from urllib.parse import urlsplit
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
def pairs(items):
 out={}
 for k,v in items:
  if k in out:raise ValueError('duplicate key')
  out[k]=v
 return out
def reject(x):raise ValueError('nonfinite JSON')
def string(v):return isinstance(v,str) and not any(0xd800<=ord(c)<=0xdfff for c in v)
def bounded(v,n):return v if string(v) and len(v)<=n else {'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
def normalize(b):
 if len(b)>2**21:raise ValueError('entity cap')
 x=json.loads(b.decode('utf8'),object_pairs_hook=pairs,parse_constant=reject)
 if not isinstance(x,dict) or x.get('status')!='ok' or x.get('message-type')!='work-list':raise ValueError('root')
 m=x.get('message')
 if not isinstance(m,dict) or type(m.get('total-results'))is not int or m['total-results']<0:raise ValueError('message')
 items=m.get('items')
 if not isinstance(items,list) or len(items)>20 or len(items)>m['total-results']:raise ValueError('items')
 out=[]
 for i,a in enumerate(items):
  if not isinstance(a,dict):raise ValueError('record')
  titles=a.get('title');valid=isinstance(titles,list) and len(titles)<=4 and all(string(t)for t in titles) and sum(map(len,titles))<=384
  names=[];authors=a.get('author')
  if isinstance(authors,list) and len(authors)<=100:
   for v in authors[:4]:
    if not isinstance(v,dict):names.append(bounded(None,128));continue
    name=v.get('name')
    if name is None:
     g=v.get('given','');f=v.get('family','');name=(g+' '+f).strip() if isinstance(g,str) and isinstance(f,str) else None
    names.append(bounded(name,128))
   ac=len(authors)
  else:ac=None
  issued=a.get('issued');parts=issued.get('date-parts') if isinstance(issued,dict) else None
  date=parts if isinstance(parts,list) and len(parts)==1 and isinstance(parts[0],list) and 1<=len(parts[0])<=3 and all(type(v)is int and 0<=v<=9999 for v in parts[0]) else {'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
  links=a.get('link');ls=[]
  if isinstance(links,list) and len(links)<=100:
   for v in links[:8]:
    if isinstance(v,dict):
     try:host=urlsplit(v.get('URL','')).hostname
     except (ValueError,TypeError,AttributeError):host=None
     ls.append(dict(domain=bounded(host,253),MIME=bounded(v.get('content-type'),64)))
    else:ls.append({'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'})
   lc=len(links)
  else:lc=None
  out.append(dict(index=i,DOI=bounded(a.get('DOI'),128),titles=titles if valid else {'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'},literal_Voynich_title=any(re.search(r'\bVoynich\b',t,re.I) is not None for t in titles) if valid else None,authors_first4=names,author_count=ac,issued_date_parts=date,type=bounded(a.get('type'),64),link_first8=ls,link_count=lc))
 return dict(total_results=m['total-results'],returned=len(out),records=out)
if __name__=='__main__':
 b=local(sys.argv[1]).read_bytes();write(sys.argv[2],dict(entity_bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),metadata=normalize(b)))
