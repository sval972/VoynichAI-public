import json
from tools.E803_contract import eligible,strict_json
CAP=2097152
IDS=['bim_early-english-books-1475-1640_the-art-of-stenographie-_willis-john_1602','bim_early-english-books-1475-1640_the-art-of-stenographie_willis-john-stenograph_1638']
def url(i):
 if type(i) is not int or i not in (0,1):raise ValueError('fixed slot')
 return 'https://archive.org/metadata/'+IDS[i]
def plan(v):
 i=v.get('index') if type(v) is dict else None
 if type(i) is not int or i not in (0,1) or v!=dict(index=i,identifier=IDS[i],url=url(i),method='GET',max_GETs=1,byte_cap=CAP,no_redirect=True):raise ValueError('exact item metadata slot')
 return True
def entity_ready(r,b,i):
 from tools.E803_contract import http_ready
 # Reuse the qualified transport predicate after substituting only its fixed URL.
 from tools.E803_contract import query_url
 expected=url(i);x=dict(r)
 if x.get('url')!=expected or x.get('resolved_url')!=expected:return False
 x.update(url=query_url(),resolved_url=query_url())
 lower=b.lower()
 return http_ready(x) and len(b)<=CAP and not lower.lstrip().startswith((b'<html',b'<!doctype html')) and not any(t in lower for t in [b'clientchallenge',b'captcha',b'access denied',b'javascript required',b'javascript is required'])
def flag(value=None,present=True):
 if not present:return dict(present=False,raw=None,type=None,state='MISSING')
 state='UNKNOWN'
 if value is True or type(value) is str and value.strip().casefold()=='true':state='EXPLICIT_TRUE'
 elif value is False or type(value) is str and value.strip().casefold()=='false':state='EXPLICIT_FALSE'
 return dict(present=True,raw=value,type=type(value).__name__,state=state)
def metadata(v,i):
 bad=dict(P2='NOT_READY',P3='NOT_READY_OR_UNKNOWN')
 if type(v) is not dict or 'error' in v or 'errcode' in v or ('success' in v and v['success'] is not True):return bad
 m=v.get('metadata');files=v.get('files')
 if type(m) is not dict or type(m.get('identifier')) is not str or m['identifier']!=IDS[i] or type(files) is not list or len(files)>50000 or any(type(f) is not dict for f in files):return bad
 pdf=[]
 for n,f in enumerate(files):
  name=f.get('name');fmt=f.get('format')
  if type(name) is str and name.casefold().endswith('.pdf') or type(fmt) is str and 'pdf' in fmt.casefold():pdf.append(dict(index=n,source_JSON_pointer='/files/'+str(n),raw=f,private_flag=flag(f.get('private'),'private' in f)))
 flags={key:flag(v.get(key),key in v) for key in ['is_dark','is_restricted']}
 flags.update({('metadata_'+key):flag(m.get(key),key in m) for key in ['access-restricted-item','restricted']})
 lexical=eligible(m)
 return dict(P2='ITEM_METADATA_SCHEMA_ONLY',P3='PDF_FILE_RECORDS_ONLY' if lexical and pdf else 'NOT_READY_OR_UNKNOWN',identifier=IDS[i],lexical_title_creator=lexical,raw_metadata=m,all_files=files,pdf_like_files=pdf,item_flags=flags,rights_fields={k:dict(raw=m[k],type=type(m[k]).__name__) for k in ['rights','licenseurl'] if k in m},file_access_or_rights_or_physical_copy_or_rules_verified=False)
def analyze(b,i):
 try:v=strict_json(b)
 except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P2='NOT_READY',P3='NOT_READY_OR_UNKNOWN',reason='STRICT_JSON_NOT_READY')
 return metadata(v,i)
def payload(x):
 t=json.dumps(x,ensure_ascii=True,separators=(',',':'))
 return (t,None) if len(t)<=200000 else (None,'READING_BOUND_EXCEEDED')
