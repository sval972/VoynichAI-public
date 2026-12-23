"""Prospective metadata-only query and lexical selection, with no book requests."""
import re,json
from urllib.parse import urlencode
from tools.E781_contract import strict_json
CAP=2097152
def query_url():
 return 'https://archive.org/advancedsearch.php?'+urlencode([('q','title:stenographie AND creator:willis AND mediatype:texts')]+[('fl[]',f) for f in ['identifier','title','creator','date','year','mediatype']]+[('sort[]','identifier asc'),('rows','50'),('page','1'),('output','json')])
def plan(v):
 if v!=dict(url=query_url(),method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True):raise ValueError('fixed sole catalogue request')
 return True
def http_ready(r):
 s=r.get('stream') or {};e=r.get('content_encoding','identity')
 return bool(r.get('status')==200 and r.get('url')==r.get('resolved_url')==query_url() and r.get('content_type') in ['application/json','text/json'] and type(e) is str and e.casefold() in ['','identity'] and r.get('error') is None and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and s.get('declared_length_matches') in [None,True] and s.get('declared_length_matches') is not False and type(s.get('declared_length_matches')) in [bool,type(None)])
def strings(v):return [v] if type(v) is str else v if type(v) is list and all(type(x) is str for x in v) else None
def eligible(d):
 if type(d) is not dict:return False
 ident=d.get('identifier');ts=strings(d.get('title'));cs=strings(d.get('creator'))
 return bool(type(ident) is str and ident not in ['.','..'] and re.fullmatch('[A-Za-z0-9._-]{1,100}',ident,re.ASCII) and ts is not None and any('stenograph' in t.casefold() for t in ts) and cs is not None and any(re.search(r'\bjohn\s+willis\b|\bwillis,\s*john\b',c.casefold()) for c in cs))
def entity_ready(r,b):
 low=b.lower();html=low.lstrip().startswith((b'<html',b'<!doctype html'))
 challenge=any(x in low for x in [b'clientchallenge',b'captcha',b'access denied',b'javascript required',b'javascript is required'])
 return http_ready(r) and len(b)<=CAP and not html and not challenge
def catalogue(v):
 bad=dict(P2='NOT_READY',P3='NOT_READY',records=[],selected_identifiers=[])
 if type(v) is not dict or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True):return bad
 h=v.get('responseHeader');r=v.get('response')
 if type(h) is not dict or type(h.get('status')) is not int or h['status']!=0 or type(r) is not dict:return bad
 n=r.get('numFound');offset=r.get('start');docs=r.get('docs')
 if type(n) is not int or n<0 or type(offset) is not int or offset!=0 or type(docs) is not list or len(docs)>50 or n<len(docs):return bad
 rows=[];seen=set();selected=[]
 for i,d in enumerate(docs):
  ok=eligible(d);identity=d.get('identifier') if type(d) is dict else None;duplicate=ok and identity in seen
  if ok and not duplicate:
   seen.add(identity)
   if len(selected)<2:selected.append(identity)
  rows.append(dict(index=i,source_JSON_pointer='/response/docs/'+str(i),identifier=identity,eligible=ok,duplicate_prior_eligible=duplicate,selected_here=ok and not duplicate and identity in selected,raw=d))
 return dict(P2='CATALOGUE_SCHEMA_ONLY',P3='LEXICAL_CATALOGUE_LEADS_ONLY' if selected else 'NOT_READY',records=rows,selected_identifiers=selected,numFound=n,start=offset,echoed_parameters=h.get('params'),all_catalogue_claimed=False,physical_copy_or_access_or_rules_verified=False)
def analyze(body):
 try:v=strict_json(body)
 except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P2='NOT_READY',P3='NOT_READY',records=[],selected_identifiers=[],reason='STRICT_JSON_NOT_READY')
 return catalogue(v)
def payload(ledger):
 s=json.dumps(ledger,ensure_ascii=True,separators=(',',':'))
 return (s,None) if len(s)<=100000 else (None,'READING_BOUND_EXCEEDED')
