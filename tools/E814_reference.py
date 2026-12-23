import hashlib,re
from tools.E784_reference import delivery_location
def selection(reg):
 a=reg['source'];entry=a['file_entry'];identifier=a['identifier'];name=entry['name']
 allowed='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-'
 assert isinstance(identifier,str) and 1<=len(identifier)<=100 and identifier not in ['.','..'] and all(c in allowed for c in identifier)
 assert isinstance(name,str) and 1<=len(name)<=100 and all(c in allowed for c in name) and name.endswith('.pdf')
 assert isinstance(entry['size'],str) and entry['size'] and all(c in '0123456789' for c in entry['size']) and 0<int(entry['size'])<=83886080
 assert isinstance(entry['md5'],str) and len(entry['md5'])==32 and all(c in '0123456789abcdef' for c in entry['md5']) and isinstance(entry['sha1'],str) and len(entry['sha1'])==40 and all(c in '0123456789abcdef' for c in entry['sha1'])
 assert all(v['state']!='EXPLICIT_TRUE' for v in a['item_flags'].values()) and a['PDF_private_flag']['state']!='EXPLICIT_TRUE'
 u=f'https://archive.org/download/{identifier}/{name}'
 assert u==reg['initial_URL'] and int(entry['size'])==reg['expected_size'] and entry['md5']==reg['expected_md5'] and entry['sha1']==reg['expected_sha1']
 return {'identifier':identifier,'filename':name,'entry':entry,'initial_URL':u,'metadata_imagecount':reg['metadata_imagecount']}
def plan(v,s):
 if not isinstance(v,dict) or type(v.get('index'))!=int or v['index'] not in [0,1] or not isinstance(v.get('url'),str) or not v['url']:raise ValueError('slot')
 expected={'index':v['index'],'url':v.get('url'),'method':'GET','max_GETs':1,'no_redirect':True}
 if v!=expected or (v['index']==0 and v['url']!=s['initial_URL']):raise ValueError('plan')
 return True
def complete(r,u):
 if r.get('url')!=u or r.get('resolved_url')!=u or r.get('error') is not None:return False
 enc=r.get('content_encoding','identity');x=r.get('stream')
 if not isinstance(enc,str) or enc.lower() not in ('','identity') or not isinstance(x,dict):return False
 return all(x.get(k) is True for k in ['complete','eof_seen']) and x.get('termination')=='eof' and x.get('exception') is None and x.get('automatic_retry') is False and x.get('unclassified_error_fragments_appended_to_entity') is False and (x.get('declared_length_matches') is True or x.get('declared_length_matches') is None)
def decision(r,b,s,u):
 completed=bool(complete(r,u));stop=r.get('status') in [401,403,429]
 for marker in (b'captcha',b'clientchallenge',b'access denied',b'javascript required',b'javascript-required',b'javascript is required'):
  if marker in b[:65536].lower():stop=True
 digest5=hashlib.md5(b).hexdigest();digest1=hashlib.sha1(b).hexdigest();e=s['entry']
 pdf=bool(completed and not stop and r.get('status')==200 and r.get('content_type')=='application/pdf' and 0<len(b)<=83886080 and len(b)==int(e['size']) and digest5==e['md5'] and digest1==e['sha1'] and b[:5]==b'%PDF-' and b.rstrip(bytes([32,9,13,10,11,12])).endswith(b'%%EOF'))
 target=delivery_location(r,s['identifier'],s['filename']) if completed and not stop and not pdf else None
 if target is not None and (chr(92) in target or target in [s['initial_URL'],u]):target=None
 return {'PDF_ready':pdf,'redirect_target':target,'complete_transfer':completed,'access_or_challenge_stop':bool(stop),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'md5':digest5,'sha1':digest1}
def count_info(s):
 counts=[];encryption=[]
 for line in s.split('\n'):
  if line.startswith('Pages:'):counts.append(line[len('Pages:'):].strip())
  if line.startswith('Encrypted:'):encryption.append(line[len('Encrypted:'):].strip())
 token=counts[0] if len(counts)==1 else '';n=int(token) if 1<=len(token)<=10 and token.isascii() and token.isdecimal() else None;clear=len(encryption)==1 and encryption[0]=='no'
 return {'page_count':n,'unencrypted':clear,'ready':n is not None and 1<=n<=200 and clear}
