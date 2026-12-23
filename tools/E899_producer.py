from pathlib import Path
import sys,json,re,hashlib,datetime
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write
from tools.E896_producer import pairs,reject,bounded
PRIOR={'a9zm4pve','p68sepu9','r3md9bpn'}
def year(v):
 if not isinstance(v,str)or not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:\d{2})?)?',v):return None
 try:return datetime.datetime.fromisoformat(v).year
 except ValueError:return None
def labels(a):return [bounded(x.get('label')if isinstance(x,dict)else None,64)for x in a[:4]]if isinstance(a,list)and len(a)<=100 else {'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
def normalize(raw):
 if len(raw)>2**21:raise ValueError('cap')
 x=json.loads(raw.decode('utf8'),object_pairs_hook=pairs,parse_constant=reject)
 if not isinstance(x,dict)or('type'in x and x['type']!='ResultList'):raise ValueError('root')
 results=x.get('results');total=x.get('totalResults')
 if not isinstance(results,list)or len(results)>10 or type(total)is not int or total<len(results):raise ValueError('results')
 rows=[];seen=set();selected=None
 for i,v in enumerate(results):
  if not isinstance(v,dict):raise ValueError('record')
  ident=bounded(v.get('id'),100);title=bounded(v.get('title'),400);wt=v.get('workType');typ=bounded(wt.get('label')if isinstance(wt,dict)else None,100);production=v.get('production');ps=[];years=[]
  if isinstance(production,list)and len(production)<=100:
   for group in production[:4]:
    dates=group.get('dates')if isinstance(group,dict)else None;ds=[]
    if isinstance(dates,list)and len(dates)<=100:
     for d in dates[:4]:
      if not isinstance(d,dict):ds.append({'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'});continue
      fr=bounded(d.get('from'),80);to=bounded(d.get('to'),80);lab=bounded(d.get('label'),200);ds.append(dict(from_value=fr,to_value=to,label=lab));y=year(fr)
      if y is not None:years.append(y)
    else:ds={'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
    ps.append(dict(dates=ds,date_count=len(dates)if isinstance(dates,list)else None))
  else:ps={'omitted':'MISSING_TYPE_OR_SCALAR_LIMIT'}
  words=set(re.findall(r'\w+',title.casefold()))if isinstance(title,str)else set();tw=typ.casefold()if isinstance(typ,str)else ''
  checks=dict(safe_id=isinstance(ident,str)and re.fullmatch('[A-Za-z0-9]{1,100}',ident)is not None,herbal_title=bool({'herbal','herbarium'}&words),manuscript_metadata='manuscript'in tw or'manuscript'in words,structured_early_from_date=any(1<=y<=1600 for y in years),not_Voynich='voynich'not in words,not_known_prior_id=isinstance(ident,str)and ident not in PRIOR)
  eligible=all(checks.values());duplicate=isinstance(ident,str)and ident in seen
  if isinstance(ident,str):seen.add(ident)
  if eligible and not duplicate and selected is None:selected=dict(index=i,id=ident)
  rows.append(dict(index=i,id=ident,title=title,referenceNumber=bounded(v.get('referenceNumber'),128),workType=typ,languages_first4=labels(v.get('languages')),availabilities_first4=labels(v.get('availabilities')),production_first4=ps,production_count=len(production)if isinstance(production,list)else None,has_advertised_thumbnail=isinstance(v.get('thumbnail'),dict)and bool(v['thumbnail']),eligibility=checks,eligible=eligible,duplicate_id=duplicate))
 return dict(total_results=total,returned=len(rows),records=rows,first_eligible_candidate=selected,prediction_at_least_one_eligible_metadata_candidate=selected is not None)
if __name__=='__main__':
 b=local(sys.argv[1]).read_bytes();write(sys.argv[2],dict(entity_bytes=len(b),SHA256=hashlib.sha256(b).hexdigest(),metadata=normalize(b)))
