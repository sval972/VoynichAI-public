from pathlib import Path
import sys,json,hashlib,re
from datetime import datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
from tools.E896_reference import choose,distinct,finite_refusal
OMIT={'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
def labels(v):
 if type(v)!=list or len(v)>100:return dict(OMIT)
 return [choose(z.get('label')if type(z)==dict else None,64)for z in v[0:4]]
def yr(v):
 if type(v)!=str:return None
 pattern=r'[0-9]{4}-[0-9]{2}-[0-9]{2}(T[0-9]{2}:[0-9]{2}:[0-9]{2}(\.[0-9]{1,9})?(Z|[+-][0-9]{2}:[0-9]{2})?)?'
 if re.fullmatch(pattern,v)is None:return None
 try:return datetime.fromisoformat(v).year
 except ValueError:return None
def normalize(b):
 if len(b)>2097152:raise ValueError('oversize')
 root=json.JSONDecoder(object_pairs_hook=distinct,parse_constant=finite_refusal).decode(b.decode('utf8'))
 if type(root)!=dict or('type'in root and root['type']!='ResultList'):raise ValueError('root shape')
 entries=root.get('results');total=root.get('totalResults')
 if type(entries)!=list or len(entries)>10 or type(total)!=int or total<len(entries):raise ValueError('list shape')
 out=[];identities=[];choice=None
 for i in range(len(entries)):
  r=entries[i]
  if type(r)!=dict:raise ValueError('item')
  ident=choose(r.get('id'),100);title=choose(r.get('title'),400);w=r.get('workType');typ=choose(w.get('label')if type(w)==dict else None,100);pr=r.get('production');pro=[];years=[]
  if type(pr)==list and len(pr)<=100:
   for item in pr[0:4]:
    dd=item.get('dates')if type(item)==dict else None;dates=[]
    if type(dd)==list and len(dd)<=100:
     for d in dd[0:4]:
      if type(d)!=dict:dates.append(dict(OMIT));continue
      start=choose(d.get('from'),80);finish=choose(d.get('to'),80);label=choose(d.get('label'),200);dates.append({'from_value':start,'to_value':finish,'label':label});y=yr(start)
      if y is not None:years+=[y]
    else:dates=dict(OMIT)
    pro.append({'dates':dates,'date_count':len(dd)if type(dd)==list else None})
  else:pro=dict(OMIT)
  words=re.findall(r'\w+',title.casefold())if type(title)==str else [];t=typ.casefold()if type(typ)==str else ''
  checks={'safe_id':type(ident)==str and bool(re.fullmatch(r'[a-zA-Z0-9]{1,100}',ident)),'herbal_title':any(w in ('herbal','herbarium')for w in words),'manuscript_metadata':'manuscript'in t or'manuscript'in words,'structured_early_from_date':any(y>=1 and y<=1600 for y in years),'not_Voynich':'voynich'not in words,'not_known_prior_id':type(ident)==str and ident not in ('a9zm4pve','p68sepu9','r3md9bpn')}
  eligible=False not in checks.values();duplicate=type(ident)==str and ident in identities
  if type(ident)==str:identities.append(ident)
  if choice is None and eligible and not duplicate:choice={'index':i,'id':ident}
  out.append({'index':i,'id':ident,'title':title,'referenceNumber':choose(r.get('referenceNumber'),128),'workType':typ,'languages_first4':labels(r.get('languages')),'availabilities_first4':labels(r.get('availabilities')),'production_first4':pro,'production_count':len(pr)if type(pr)==list else None,'has_advertised_thumbnail':type(r.get('thumbnail'))==dict and bool(r['thumbnail']),'eligibility':checks,'eligible':eligible,'duplicate_id':duplicate})
 return {'total_results':total,'returned':len(out),'records':out,'first_eligible_candidate':choice,'prediction_at_least_one_eligible_metadata_candidate':choice is not None}
if __name__=='__main__':
 h=hashlib.sha256();parts=[];n=0
 with local(sys.argv[1]).open('rb')as f:
  while True:
   b=f.read(8191)
   if not b:break
   n+=len(b)
   if n>2097152:raise ValueError('cap')
   h.update(b);parts.append(b)
 write(sys.argv[2],dict(entity_bytes=n,SHA256=h.hexdigest(),metadata=normalize(b''.join(parts))))
