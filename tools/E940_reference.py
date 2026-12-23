"""B: iterative JSON walk, separate schema/ee loops, scalar DOI/URL helpers."""
import json,math
from urllib.parse import urlsplit
from tools.E940_io import CAP,TITLE
from tools.E939_reference import doi_ok,public_url,normalized
def omitted():return {'omitted':'MISSING_TYPE_UNSAFE_OR_SCALAR_LIMIT'}
def bounded(x,n):return x if type(x)==str and 1<=len(x)<=n else omitted()
def unique(rows):
 d={}
 for key,value in rows:
  if key in d:raise ValueError('dupe')
  d[key]=value
 return d
def number(x):
 if type(x)!=str or not 1<=len(x)<=20 or any(c not in '0123456789'for c in x):raise ValueError('count')
 return int(x)
def normalize(raw):
 if type(raw)!=bytes or len(raw)>CAP:raise ValueError('size')
 obj=json.loads(raw.decode('utf8'),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in()).throw(ValueError('finite')));todo=[(obj,0)];nodes=0
 while todo:
  value,depth=todo.pop();nodes+=1
  if depth>16 or nodes>10000:raise ValueError('tree')
  if type(value)==str and any(55296<=ord(c)<=57343 for c in value):raise ValueError('surrogate')
  if type(value)==float and not math.isfinite(value):raise ValueError('finite')
  if type(value)==list:todo.extend((x,depth+1)for x in value)
  if type(value)==dict:
   for k,v in value.items():todo.append((k,depth+1));todo.append((v,depth+1))
 if type(obj)!=dict or type(obj.get('result'))!=dict:raise ValueError('root')
 result=obj['result'];s=result.get('status');h=result.get('hits')
 if type(s)!=dict or s.get('@code')!='200'or type(s.get('text'))!=str or s['text'].casefold()!='ok'or type(h)!=dict:raise ValueError('status')
 total=number(h.get('@total'));sent=number(h.get('@sent'))
 if sent>1:raise ValueError('sent')
 if 'hit'in h:
  values=h['hit']
  if type(values)==dict:values=[values]
 else:
  if sent!=0:raise ValueError('missing')
  values=[]
 if type(values)!=list or len(values)!=sent or sent>total:raise ValueError('hits')
 rows=[];answer=False;tag='NO_TARGET_POINTER'
 for hit in values:
  if type(hit)!=dict or type(hit.get('info'))!=dict:raise ValueError('info')
  info=hit['info'];t=info.get('title');assessable=type(t)==str and 1<=len(t)<=2048;canonical=None
  if assessable:
   canonical=normalized(t)
   if canonical[-1:]=='.':canonical=canonical[:-1]
  same=canonical==normalized(TITLE)if assessable else None
  candidates=[];links=[];errors=[]
  def add(field,literal,kind):
   doi=literal
   if kind=='URI':
    found=False
    for p in ('http://doi.org/','https://doi.org/','http://dx.doi.org/','https://dx.doi.org/'):
     if literal[:len(p)]==p:doi=literal[len(p):];found=True;break
    if not found:return
   valid=doi_ok(doi);shown=literal if type(literal)==str and len(literal)<=2048 else omitted()
   candidates.append({'field':field,'literal':shown,'kind':kind,'DOI':doi if valid else None,'status':'VALID'if valid else'REFUSED'})
  for field in ('doi','DOI'):
   if field in info:add('info.'+field,info[field],'DIRECT')
  if 'ee'in info:
   ee=info['ee'];entries=ee if type(ee)==list else[ee]
   if type(ee)==list and len(ee)>8:errors.append('EE_LIST_LIMIT');entries=[]
   for index in range(len(entries)):
    value=entries[index];field='info.ee['+str(index)+']';literal=None;source_type=None
    if type(value)==str:literal=value
    elif type(value)==dict and len(value)in (1,2)and 'text'in value and all(k in ('text','@type')for k in value)and('@type'not in value or type(value['@type'])==str and len(value['@type'])<=64):literal=value['text'];source_type=value.get('@type')
    else:errors.append(field+':FORM')
    if type(literal)!=str or len(literal)==0 or len(literal)>2048:
     if literal is not None or type(value)in (str,dict):errors.append(field+':TEXT')
    else:links.append(dict(field=field,literal=literal,source_type=source_type));add(field,literal,'URI')
  closed=[]
  for link in links:
   literal=link['literal'];uri=None
   try:uri=urlsplit(literal)
   except ValueError:pass
   if uri is not None and uri.scheme.lower()in ('http','https')and literal.lower().startswith(uri.scheme.lower()+'://')and uri.hostname is not None and uri.hostname.lower()=='ieeexplore.ieee.org'and uri.path.lower()in ('/document/8270154','/document/8270154/','/abstract/document/8270154','/abstract/document/8270154/'):closed.append(link['field'])
  keys=[];groups=[]
  for item in candidates:
   if item['status']!='VALID':continue
   key=item['DOI'].lower()
   if key not in keys:keys.append(key);groups.append(dict(comparison_key=key,literals=[]))
   groups[keys.index(key)]['literals'].append(dict(field=item['field'],DOI=item['DOI']))
  why=[]
  if closed:why.append('KNOWN_CLOSED_IEEE_IDENTIFIER')
  if errors:why.append('EE_FORM')
  if any(item['status']=='REFUSED'for item in candidates):why.append('REFUSED_DOI_CANDIDATE')
  if len(groups)>1:why.append('CONFLICTING_DOI_GROUPS')
  if not assessable:why.append('UNASSESSABLE_TITLE')
  if why:answer=None;tag='NOT_READY_'+why[0]
  elif same is False or len(candidates)==0:answer=False;tag='NO_TARGET_POINTER'
  else:answer=True;tag='DBLP_TARGET_DOI_METADATA_POINTER_ONLY'
  selected=None
  for item in candidates:
   if item['status']=='VALID':selected=item['DOI'];break
  auxiliary={}
  for field,limit in (('year',16),('venue',512),('type',512),('key',512),('pages',64)):auxiliary[field]=bounded(info.get(field),limit)
  if 'authors'in info and len(json.dumps(info['authors'],sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False))<=8192:auxiliary['authors_literal_JSON']=info['authors']
  else:auxiliary['authors_literal_JSON']=omitted()
  auxiliary['info.url']=public_url(info.get('url'))or omitted();auxiliary['hit.url']=public_url(hit.get('url'))or omitted()
  rows.append(dict(raw_title=t if assessable else omitted(),derived_title=canonical,title_assessable=assessable,target_title_match=same,DOI_candidates=candidates,ee_literals=links,ee_form_errors=errors,DOI_casefold_groups=groups,closed_IEEE_fields=closed,rejection_reasons=why,derived_DOI_URL='https://doi.org/'+selected if answer is True else None,auxiliary=auxiliary))
 return dict(total_results=total,returned=sent,records=rows,target_key_literal=TITLE,target_derived_title=normalized(TITLE),title_comparison='REMOVE_UNICODE_WHITESPACE_CASEFOLD_ONE_OPTIONAL_RETURNED_TERMINAL_PERIOD',DOI_comparison_policy='ASCII_CASEFOLD_RETAIN_ALL_LITERALS',query_echo=bounded(result.get('query'),2048),JSON_nodes_checked=nodes,prediction_pass=answer,P1=tag,catalogue_not_original_paper_identity_GT_or_TRAIN_admission=True)
