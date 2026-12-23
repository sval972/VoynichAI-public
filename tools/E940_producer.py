"""A: recursive JSON tree, explicit ordered DOI candidates and regex closed ID."""
import json,math,re
from tools.E940_io import CAP,TITLE
from tools.E939_producer import doi_ok,public_url,normalized
OMIT={'omitted':'MISSING_TYPE_UNSAFE_OR_SCALAR_LIMIT'}
PREFIXES=['http://doi.org/','https://doi.org/','http://dx.doi.org/','https://dx.doi.org/']
def bounded(v,n):return v if type(v)is str and 0<len(v)<=n else dict(OMIT)
def pairs(rows):
 out={}
 for k,v in rows:
  if k in out:raise ValueError('duplicate')
  out[k]=v
 return out
def decimal(v):
 if type(v)is not str or re.fullmatch(r'[0-9]{1,20}',v,re.ASCII)is None:raise ValueError('count')
 return int(v)
def normalize(raw):
 if type(raw)is not bytes or len(raw)>CAP:raise ValueError('cap')
 obj=json.loads(raw.decode('utf8','strict'),object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in()).throw(ValueError('constant')));count=0
 def tree(v,d):
  nonlocal count
  count+=1
  if count>10000 or d>16:raise ValueError('tree')
  if type(v)is str and any(0xd800<=ord(c)<=0xdfff for c in v):raise ValueError('scalar')
  if type(v)is float and not math.isfinite(v):raise ValueError('finite')
  if type(v)is dict:
   for k,x in v.items():tree(k,d+1);tree(x,d+1)
  elif type(v)is list:
   for x in v:tree(x,d+1)
 tree(obj,0)
 if type(obj)is not dict or type(obj.get('result'))is not dict:raise ValueError('root')
 r=obj['result'];status=r.get('status');hits=r.get('hits')
 if type(status)is not dict or status.get('@code')!='200'or type(status.get('text'))is not str or status['text'].casefold()!='ok'or type(hits)is not dict:raise ValueError('status')
 total=decimal(hits.get('@total'));sent=decimal(hits.get('@sent'))
 if sent not in [0,1]:raise ValueError('sent')
 if 'hit'not in hits:
  if sent:raise ValueError('absent')
  items=[]
 else:
  value=hits['hit'];items=[value]if type(value)is dict else value
 if type(items)is not list or len(items)!=sent or sent>total:raise ValueError('hits')
 records=[];pred=False;reason='NO_TARGET_POINTER'
 for hit in items:
  if type(hit)is not dict or type(hit.get('info'))is not dict:raise ValueError('hit')
  info=hit['info'];title=info.get('title');title_ok=type(title)is str and 0<len(title)<=2048
  derived=normalized(title)if title_ok else None
  if derived is not None and derived.endswith('.'):derived=derived[:-1]
  match=derived==normalized(TITLE)if title_ok else None
  candidates=[];ee_rows=[];form_errors=[]
  def candidate(field,literal,kind):
   payload=literal
   if kind=='URI':
    prefix=next((x for x in PREFIXES if literal.startswith(x)),None)
    if prefix is None:return
    payload=literal[len(prefix):]
   valid=doi_ok(payload)
   candidates.append(dict(field=field,literal=literal if type(literal)is str and len(literal)<=2048 else dict(OMIT),kind=kind,DOI=payload if valid else None,status='VALID'if valid else'REFUSED'))
  for field in ['doi','DOI']:
   if field in info:candidate('info.'+field,info[field],'DIRECT')
  if 'ee'in info:
   value=info['ee'];seq=value if type(value)is list else[value]
   if type(value)is list and len(value)>8:form_errors.append('EE_LIST_LIMIT');seq=[]
   for i,item in enumerate(seq):
    field='info.ee['+str(i)+']';text=None;kind=None
    if type(item)is str:text=item
    elif type(item)is dict and set(item)in [{'text'},{'text','@type'}]and('text'in item)and('@type'not in item or type(item['@type'])is str and len(item['@type'])<=64):text=item['text'];kind=item.get('@type')
    else:form_errors.append(field+':FORM')
    if type(text)is not str or not 0<len(text)<=2048:
     if text is not None or type(item)is str or type(item)is dict:form_errors.append(field+':TEXT')
     continue
    ee_rows.append(dict(field=field,literal=text,source_type=kind));candidate(field,text,'URI')
  closed=[]
  for row in ee_rows:
   if re.fullmatch(r'https?://(?:[^/?#@]*@)?ieeexplore\.ieee\.org(?::[^/?#]*)?/(?:abstract/)?document/8270154/?(?:[?#].*)?',row['literal'],re.IGNORECASE|re.ASCII):closed.append(row['field'])
  groups=[]
  for c in candidates:
   if c['status']=='VALID':
    key=c['DOI'].casefold()
    if key not in [x['comparison_key']for x in groups]:groups.append(dict(comparison_key=key,literals=[]))
    next(x for x in groups if x['comparison_key']==key)['literals'].append(dict(field=c['field'],DOI=c['DOI']))
  rejects=[]
  if closed:rejects.append('KNOWN_CLOSED_IEEE_IDENTIFIER')
  if form_errors:rejects.append('EE_FORM')
  if any(c['status']=='REFUSED'for c in candidates):rejects.append('REFUSED_DOI_CANDIDATE')
  if len(groups)>1:rejects.append('CONFLICTING_DOI_GROUPS')
  if not title_ok:rejects.append('UNASSESSABLE_TITLE')
  if rejects:pred=None;reason='NOT_READY_'+rejects[0]
  elif not match or not candidates:pred=False;reason='NO_TARGET_POINTER'
  else:pred=True;reason='DBLP_TARGET_DOI_METADATA_POINTER_ONLY'
  first=next((c['DOI']for c in candidates if c['status']=='VALID'),None)
  authors=info.get('authors');encoded=json.dumps(authors,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)if'authors'in info else None
  aux={field:bounded(info.get(field),cap)for field,cap in [('year',16),('venue',512),('type',512),('key',512),('pages',64)]}
  aux['authors_literal_JSON']=authors if encoded is not None and len(encoded)<=8192 else dict(OMIT)
  for key,v in [('info.url',info.get('url')),('hit.url',hit.get('url'))]:aux[key]=public_url(v)or dict(OMIT)
  records.append(dict(raw_title=title if title_ok else dict(OMIT),derived_title=derived,title_assessable=title_ok,target_title_match=match,DOI_candidates=candidates,ee_literals=ee_rows,ee_form_errors=form_errors,DOI_casefold_groups=groups,closed_IEEE_fields=closed,rejection_reasons=rejects,derived_DOI_URL='https://doi.org/'+first if pred is True else None,auxiliary=aux))
 return dict(total_results=total,returned=sent,records=records,target_key_literal=TITLE,target_derived_title=normalized(TITLE),title_comparison='REMOVE_UNICODE_WHITESPACE_CASEFOLD_ONE_OPTIONAL_RETURNED_TERMINAL_PERIOD',DOI_comparison_policy='ASCII_CASEFOLD_RETAIN_ALL_LITERALS',query_echo=bounded(r.get('query'),2048),JSON_nodes_checked=count,prediction_pass=pred,P1=reason,catalogue_not_original_paper_identity_GT_or_TRAIN_admission=True)
