import hashlib,re
from tools.E784_contract import redirect_target
CAP=83886080;ERROR_CAP=65536
def selection(reg):
 s=reg['source'];e=s['file_entry'];identity=s['identifier'];name=e['name']
 assert re.fullmatch('[A-Za-z0-9._-]{1,100}',identity,re.ASCII) and identity not in ('.','..') and re.fullmatch('[A-Za-z0-9._-]{1,100}',name,re.ASCII) and name.endswith('.pdf')
 assert type(e['size']) is str and re.fullmatch('[0-9]+',e['size'],re.ASCII) and 0<int(e['size'])<=CAP and re.fullmatch('[0-9a-f]{32}',e['md5']) and re.fullmatch('[0-9a-f]{40}',e['sha1'])
 assert not any(f['state']=='EXPLICIT_TRUE' for f in s['item_flags'].values()) and s['PDF_private_flag']['state']!='EXPLICIT_TRUE'
 url='https://archive.org/download/'+identity+'/'+name
 assert url==reg['initial_URL'] and int(e['size'])==reg['expected_size'] and e['md5']==reg['expected_md5'] and e['sha1']==reg['expected_sha1']
 return dict(identifier=identity,filename=name,entry=e,initial_URL=url,metadata_imagecount=reg['metadata_imagecount'])
def plan(v,s):
 if type(v) is not dict or type(v.get('index')) is not int or v['index'] not in (0,1) or type(v.get('url')) is not str or not v['url'] or v!=dict(index=v['index'],url=v.get('url'),method='GET',max_GETs=1,no_redirect=True):raise ValueError('request plan')
 if v['index']==0 and v['url']!=s['initial_URL']:raise ValueError('initial URL')
 return True
def complete(r,u):
 st=r.get('stream');e=r.get('content_encoding','identity')
 return bool(r.get('url')==r.get('resolved_url')==u and r.get('error') is None and type(e) is str and e.casefold() in ('','identity') and type(st) is dict and st.get('complete') is True and st.get('eof_seen') is True and st.get('termination')=='eof' and st.get('exception') is None and st.get('automatic_retry') is False and st.get('unclassified_error_fragments_appended_to_entity') is False and (st.get('declared_length_matches') is True or st.get('declared_length_matches') is None))
def decision(r,b,s,u):
 done=complete(r,u);low=b[:65536].lower();blocked=r.get('status') in (401,403,429) or any(t in low for t in [b'captcha',b'clientchallenge',b'access denied',b'javascript required',b'javascript-required',b'javascript is required'])
 md5=hashlib.md5(b).hexdigest();sha1=hashlib.sha1(b).hexdigest();e=s['entry']
 ready=bool(done and not blocked and r.get('status')==200 and r.get('content_type')=='application/pdf' and 0<len(b)<=CAP and len(b)==int(e['size']) and md5==e['md5'] and sha1==e['sha1'] and b.startswith(b'%PDF-') and b.rstrip(b' \t\r\n\v\f').endswith(b'%%EOF'))
 target=redirect_target(r,s['identifier'],s['filename']) if done and not blocked and not ready else None
 if target is not None and ('\\' in target or target==s['initial_URL'] or target==u):target=None
 return dict(PDF_ready=ready,redirect_target=target,complete_transfer=done,access_or_challenge_stop=bool(blocked),bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),md5=md5,sha1=sha1)
def count_info(text):
 pages=re.findall(r'^Pages:([^\r\n]*)\r?$',text,re.M);encrypted=re.findall(r'^Encrypted:([^\r\n]*)\r?$',text,re.M)
 token=pages[0].strip() if len(pages)==1 else ''
 count=int(token) if 1<=len(token)<=10 and re.fullmatch('[0-9]+',token,re.ASCII) else None
 return dict(page_count=count,unencrypted=len(encrypted)==1 and encrypted[0].strip()=='no',ready=count is not None and 1<=count<=200 and len(encrypted)==1 and encrypted[0].strip()=='no')
