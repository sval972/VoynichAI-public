import hashlib,re
from urllib.parse import urlsplit,urljoin
from tools import E850_io as io
ID='botanicalmagazi00unkngoog';NAMES=[ID+'.pdf',ID+'_scandata.xml'];URLS=['https://archive.org/download/'+ID+'/'+n for n in NAMES]
HEADERS={'User-Agent':'VoynichAI bounded botanical source byte acquisition','Accept':'application/pdf,application/xml,text/xml,application/octet-stream','Accept-Encoding':'identity'}
ASSETS=[dict(asset=0,filename=NAMES[0],kind='PDF',initial_URL=URLS[0],cap=8388608,expected_size=4008040,expected_MD5='2483765bcc14ddb9b1d9b1ea7649504c',expected_SHA1='5997d23c33e83cd2efcaeb2f0a84a4bf8ffd3f1a'),dict(asset=1,filename=NAMES[1],kind='XML',initial_URL=URLS[1],cap=131072,expected_size=68828,expected_MD5='02afbdedd83e58e86ec35ccb86106100',expected_SHA1='ce7f16a340155fd1dfaf5a6dcfdbb95890d57392')]
REDIRECTS=[301,302,303,307,308]
def plan(out,fixture_assets=None):
 if fixture_assets is not None:assert io.synthetic(out)
 return dict(assets=ASSETS if fixture_assets is None else fixture_assets,max_GETs=6,max_redirects_per_asset=2,second_asset_requires_first_ready=True,no_retries=True,SYNTHETIC=fixture_assets is not None)
def check_plan(v,out):
 assert set(v)=={'assets','max_GETs','max_redirects_per_asset','second_asset_requires_first_ready','no_retries','SYNTHETIC'} and type(v['max_GETs'])is int and v['max_GETs']==6 and type(v['max_redirects_per_asset'])is int and v['max_redirects_per_asset']==2 and v['second_asset_requires_first_ready']is True and v['no_retries']is True
 assert type(v['SYNTHETIC'])is bool and type(v['assets'])is list and len(v['assets'])==2 and all(type(a)is dict and type(a.get('asset'))is int and type(a.get('cap'))is int and type(a.get('expected_size'))is int for a in v['assets'])
 if not io.synthetic(out):assert out==io.BASE+'/run' and v==plan(out)
 else:
  assert v['SYNTHETIC']is True and type(v['assets'])is list and len(v['assets'])==2
  for a,actual in zip(v['assets'],ASSETS):
   assert set(a)==set(actual) and all(a[k]==actual[k] for k in ['asset','filename','kind','initial_URL','cap']) and type(a['expected_size'])is int and 0<a['expected_size']<=a['cap'] and re.fullmatch('[0-9a-f]{32}',a['expected_MD5']) and re.fullmatch('[0-9a-f]{40}',a['expected_SHA1'])
 return v['assets']
def safe_url(url,asset):
 if type(url)is not str or not 1<=len(url)<=8192 or '#'in url or any(ord(c)<33 or ord(c)>126 for c in url):return False
 try:p=urlsplit(url);host=p.hostname;port=p.port
 except ValueError:return False
 if p.scheme!='https' or not host or not(host=='archive.org' or host.endswith('.archive.org')) or p.username is not None or p.password is not None or port not in [None,443]:return False
 if any(re.fullmatch('[a-z0-9](?:[a-z0-9-]*[a-z0-9])?',s)is None for s in host.split('.')):return False
 name=re.escape(asset['filename']);item=re.escape(ID)
 return re.fullmatch('/(?:download/'+item+'/'+name+'|(?:[0-9]+/)?items/'+item+'/'+name+')',p.path)is not None
def redirect(url,locations,asset,seen):
 if type(locations)is not list or len(locations)!=1 or type(locations[0])is not str:return None
 loc=locations[0]
 if not loc or any(ord(c)<33 or ord(c)>126 for c in loc):return None
 try:
  if any(s in ['.','..'] for s in urlsplit(loc).path.split('/')):return None
  target=urljoin(url,loc)
 except ValueError:return None
 return target if safe_url(target,asset) and target not in seen else None
def transfer_ready(r,b,asset):
 if type(r)is not dict or type(b)is not bytes or type(r.get('status'))is not int or not safe_url(r.get('url'),asset) or r.get('resolved_url')!=r['url'] or r.get('error')is not None:return False
 if len(b)>(asset['cap'] if r['status']==200 else 65536):return False
 enc=r.get('content_encoding','identity');s=r.get('stream')
 return type(enc)is str and enc.casefold() in ['','identity'] and type(s)is dict and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def digests(b):return dict(MD5=hashlib.md5(b).hexdigest(),SHA1=hashlib.sha1(b).hexdigest(),SHA256=hashlib.sha256(b).hexdigest())
def signature(b,kind):
 if kind=='PDF':return b.startswith(b'%PDF-')
 s=b[3:] if b.startswith(b'\xef\xbb\xbf') else b''+b;s=s.lstrip(b' \t\r\n');return s.startswith((b'<?xml',b'<book'))
def file_ready(r,b,a):
 h=digests(b)
 return transfer_ready(r,b,a) and r['status']==200 and len(b)==a['expected_size'] and h['MD5']==a['expected_MD5'] and h['SHA1']==a['expected_SHA1'] and signature(b,a['kind']),h
