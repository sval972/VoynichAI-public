"""Separate specification; imports no E803 producer or runner."""
import re,json
from urllib.parse import quote_plus
from tools.E781_reference import decode
LIMIT=2097152
def expected_url():
 pairs=[('q','title:stenographie AND creator:willis AND mediatype:texts')]
 pairs += [('fl[]',x) for x in ('identifier','title','creator','date','year','mediatype')]
 pairs += [('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')]
 return 'https://archive.org/advancedsearch.php?'+'&'.join(quote_plus(k)+'='+quote_plus(v) for k,v in pairs)
def plan(v):
 if v!={'url':expected_url(),'method':'GET','max_GETs':1,'byte_cap':LIMIT,'no_redirect':True}:raise ValueError('single exact request')
 return True
def accepted(r):
 if r.get('url')!=expected_url() or r.get('resolved_url')!=expected_url() or r.get('status')!=200 or r.get('error') is not None:return False
 if r.get('content_type') not in ('text/json','application/json'):return False
 e=r.get('content_encoding','identity')
 if not isinstance(e,str) or e.lower() not in ('','identity'):return False
 s=r.get('stream')
 if not isinstance(s,dict):return False
 return s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and (s.get('declared_length_matches') is None or s.get('declared_length_matches') is True)
def values(x):
 if isinstance(x,str):return [x]
 if isinstance(x,list) and all(isinstance(y,str) for y in x):return x
 return None
def admissible(d):
 if not isinstance(d,dict):return False
 ident=d.get('identifier')
 if not isinstance(ident,str) or ident in ('.','..') or not 1<=len(ident)<=100 or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-' for c in ident):return False
 titles=values(d.get('title'));creators=values(d.get('creator'))
 if titles is None or creators is None:return False
 title_ok=any(t.casefold().find('stenograph')>=0 for t in titles)
 author_ok=False
 for c in creators:
  if re.search(r'\bjohn\s+willis\b|\bwillis,\s*john\b',c.casefold()):author_ok=True
 return title_ok and author_ok
def entity_ready(r,b):
 if not accepted(r) or len(b)>LIMIT:return False
 lower=b.lower()
 if lower.lstrip().startswith(b'<html') or lower.lstrip().startswith(b'<!doctype html'):return False
 for token in (b'clientchallenge',b'captcha',b'access denied',b'javascript required',b'javascript is required'):
  if lower.find(token)>=0:return False
 return True
def catalogue(v):
 bad={'P2':'NOT_READY','P3':'NOT_READY','records':[],'selected_identifiers':[]}
 if not isinstance(v,dict) or any(k in v for k in ('error','errcode')) or ('success' in v and v['success'] is not True):return bad
 h=v.get('responseHeader');r=v.get('response')
 if not isinstance(h,dict) or type(h.get('status'))!=int or h['status']!=0 or not isinstance(r,dict):return bad
 count=r.get('numFound');offset=r.get('start');docs=r.get('docs')
 if type(count)!=int or count<0 or type(offset)!=int or offset!=0 or not isinstance(docs,list) or len(docs)>50 or count<len(docs):return bad
 identities=[];already=[];out=[]
 for n in range(len(docs)):
  d=docs[n];ident=d.get('identifier') if isinstance(d,dict) else None;ok=admissible(d);duplicate=ok and ident in already;here=False
  if ok and not duplicate:
   already.append(ident)
   if len(identities)<2:identities.append(ident);here=True
  out.append({'index':n,'source_JSON_pointer':'/response/docs/'+str(n),'identifier':ident,'eligible':ok,'duplicate_prior_eligible':duplicate,'selected_here':here,'raw':d})
 return {'P2':'CATALOGUE_SCHEMA_ONLY','P3':'LEXICAL_CATALOGUE_LEADS_ONLY' if identities else 'NOT_READY','records':out,'selected_identifiers':identities,'numFound':count,'start':offset,'echoed_parameters':h.get('params'),'all_catalogue_claimed':False,'physical_copy_or_access_or_rules_verified':False}
def analyze(b):
 try:v=decode(b)
 except (ValueError,UnicodeError,RecursionError,OverflowError):return {'P2':'NOT_READY','P3':'NOT_READY','records':[],'selected_identifiers':[],'reason':'STRICT_JSON_NOT_READY'}
 return catalogue(v)
def payload(x):
 s=json.dumps(x,separators=(',',':'),ensure_ascii=True)
 if len(s)>100000:return None,'READING_BOUND_EXCEEDED'
 return s,None
