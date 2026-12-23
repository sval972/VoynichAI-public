import json
from tools.E803_reference import admissible,decode
IDENTIFIERS=('bim_early-english-books-1475-1640_the-art-of-stenographie-_willis-john_1602','bim_early-english-books-1475-1640_the-art-of-stenographie_willis-john-stenograph_1638')
def expected_url(i):
 if type(i)!=int or i not in [0,1]:raise ValueError('slot')
 return 'https://archive.org/metadata/'+IDENTIFIERS[i]
def plan(v):
 if not isinstance(v,dict):raise ValueError('plan')
 i=v.get('index')
 if type(i)!=int or i not in [0,1]:raise ValueError('index')
 if v!={'index':i,'identifier':IDENTIFIERS[i],'url':expected_url(i),'method':'GET','max_GETs':1,'byte_cap':2097152,'no_redirect':True}:raise ValueError('fixed plan')
 return True
def entity_ready(r,b,i):
 if r.get('url')!=expected_url(i) or r.get('resolved_url')!=expected_url(i) or r.get('status')!=200 or r.get('error') is not None:return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 if not isinstance(e,str) or e.lower() not in ('','identity') or r.get('content_type') not in ('application/json','text/json') or not isinstance(s,dict):return False
 if not(s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and s.get('automatic_retry') is False and s.get('unclassified_error_fragments_appended_to_entity') is False and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)):return False
 low=b.lower()
 return len(b)<=2097152 and not low.lstrip().startswith((b'<html',b'<!doctype html')) and all(x not in low for x in (b'clientchallenge',b'captcha',b'access denied',b'javascript required',b'javascript is required'))
def flag(v=None,present=True):
 if not present:return {'present':False,'raw':None,'type':None,'state':'MISSING'}
 state='UNKNOWN'
 if isinstance(v,str):
  x=v.strip().casefold()
  if x=='true':state='EXPLICIT_TRUE'
  elif x=='false':state='EXPLICIT_FALSE'
 elif type(v)==bool:state='EXPLICIT_TRUE' if v else 'EXPLICIT_FALSE'
 return {'present':True,'raw':v,'type':type(v).__name__,'state':state}
def metadata(v,i):
 bad={'P2':'NOT_READY','P3':'NOT_READY_OR_UNKNOWN'}
 if not isinstance(v,dict) or any(k in v for k in ('error','errcode')) or ('success' in v and v['success'] is not True):return bad
 m=v.get('metadata');fs=v.get('files')
 if not isinstance(m,dict) or not isinstance(m.get('identifier'),str) or m['identifier']!=IDENTIFIERS[i] or not isinstance(fs,list) or len(fs)>50000 or any(not isinstance(f,dict) for f in fs):return bad
 rows=[]
 for n in range(len(fs)):
  f=fs[n];name=f.get('name');fmt=f.get('format');is_pdf=isinstance(name,str) and name.lower().endswith('.pdf') or isinstance(fmt,str) and fmt.lower().find('pdf')>=0
  if is_pdf:rows.append({'index':n,'source_JSON_pointer':'/files/'+str(n),'raw':f,'private_flag':flag(f.get('private'),'private' in f)})
 flags={}
 for k in ('is_dark','is_restricted'):flags[k]=flag(v.get(k),k in v)
 for k in ('access-restricted-item','restricted'):flags['metadata_'+k]=flag(m.get(k),k in m)
 rights={}
 for k in ('rights','licenseurl'):
  if k in m:rights[k]={'raw':m[k],'type':type(m[k]).__name__}
 ok=admissible(m)
 return {'P2':'ITEM_METADATA_SCHEMA_ONLY','P3':'PDF_FILE_RECORDS_ONLY' if ok and rows else 'NOT_READY_OR_UNKNOWN','identifier':IDENTIFIERS[i],'lexical_title_creator':ok,'raw_metadata':m,'all_files':fs,'pdf_like_files':rows,'item_flags':flags,'rights_fields':rights,'file_access_or_rights_or_physical_copy_or_rules_verified':False}
def analyze(b,i):
 try:v=decode(b)
 except (ValueError,UnicodeError,RecursionError,OverflowError):return {'P2':'NOT_READY','P3':'NOT_READY_OR_UNKNOWN','reason':'STRICT_JSON_NOT_READY'}
 return metadata(v,i)
def payload(x):
 text=json.dumps(x,separators=(',',':'),ensure_ascii=True)
 if len(text)>200000:return None,'READING_BOUND_EXCEEDED'
 return text,None
