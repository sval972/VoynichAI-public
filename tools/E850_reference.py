import re
from urllib.parse import urlsplit,urljoin
from tools import E850_io as io
ID='botanicalmagazi00unkngoog';NAMES=(ID+'.pdf',ID+'_scandata.xml');URLS=tuple('https://archive.org/download/'+ID+'/'+n for n in NAMES)
ASSETS=[dict(asset=0,filename=NAMES[0],kind='PDF',initial_URL=URLS[0],cap=8*1024*1024,expected_size=4008040,expected_MD5='2483765bcc14ddb9b1d9b1ea7649504c',expected_SHA1='5997d23c33e83cd2efcaeb2f0a84a4bf8ffd3f1a'),dict(asset=1,filename=NAMES[1],kind='XML',initial_URL=URLS[1],cap=128*1024,expected_size=68828,expected_MD5='02afbdedd83e58e86ec35ccb86106100',expected_SHA1='ce7f16a340155fd1dfaf5a6dcfdbb95890d57392')]
HEADERS={'User-Agent':'VoynichAI bounded botanical source byte acquisition','Accept':'application/pdf,application/xml,text/xml,application/octet-stream','Accept-Encoding':'identity'}
def plan(v,out):
 assert isinstance(v,dict) and set(v)=={'assets','max_GETs','max_redirects_per_asset','second_asset_requires_first_ready','no_retries','SYNTHETIC'} and type(v['max_GETs'])==int and v['max_GETs']==6 and type(v['max_redirects_per_asset'])==int and v['max_redirects_per_asset']==2 and v['second_asset_requires_first_ready']is True and v['no_retries']is True
 assert isinstance(v['assets'],list) and len(v['assets'])==2 and all(isinstance(a,dict) and type(a.get('asset'))==int and type(a.get('cap'))==int and type(a.get('expected_size'))==int for a in v['assets'])
 if not io.synthetic(out):assert out==io.BASE+'/run' and v['assets']==ASSETS and v['SYNTHETIC']is False
 else:
  assert v['SYNTHETIC']is True and isinstance(v['assets'],list) and len(v['assets'])==2
  for i in range(2):
   a=v['assets'][i];fixed=ASSETS[i];assert isinstance(a,dict) and set(a)==set(fixed) and all(a[k]==fixed[k] for k in ('asset','filename','kind','initial_URL','cap')) and type(a['expected_size'])==int and 1<=a['expected_size']<=a['cap']
   for key,n in [('expected_MD5',32),('expected_SHA1',40)]:assert isinstance(a[key],str) and len(a[key])==n and all(c in '0123456789abcdef' for c in a[key])
 return v['assets']
def safe_url(value,asset):
 if not isinstance(value,str) or not 0<len(value)<=8192 or any(ord(c)<=32 or ord(c)>=127 for c in value) or '#'in value:return False
 try:u=urlsplit(value);host=u.hostname;port=u.port
 except ValueError:return False
 if u.scheme!='https' or not host or u.username is not None or u.password is not None or port not in (None,443):return False
 labels=host.split('.')
 if labels[-2:]!=['archive','org'] or any(not s or not s[0].isalnum() or not s[-1].isalnum() or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-' for c in s) for s in labels):return False
 parts=u.path.split('/');name=asset['filename']
 return parts in [['','download',ID,name],['','items',ID,name]] or len(parts)==5 and parts[0]=='' and parts[1]!='' and all(c in '0123456789' for c in parts[1]) and parts[2:]==['items',ID,name]
def redirect(current,locations,asset,seen):
 if not isinstance(locations,list) or len(locations)!=1 or not isinstance(locations[0],str):return None
 location=locations[0]
 if not location or any(ord(c)<=32 or ord(c)>=127 for c in location):return None
 try:
  if set(urlsplit(location).path.split('/'))&{'.','..'}:return None
  value=urljoin(current,location)
 except ValueError:return None
 return value if value not in seen and safe_url(value,asset) else None
def transfer_ready(r,b,a):
 if not isinstance(r,dict) or not isinstance(b,bytes) or type(r.get('status'))!=int or not safe_url(r.get('url'),a) or r.get('resolved_url')!=r['url'] or r.get('error')is not None:return False
 if len(b)>(a['cap'] if r['status']==200 else 65536):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def signature(b,kind):
 if kind=='PDF':return b[:5]==b'%PDF-'
 pos=3 if b[:3]==bytes([239,187,191]) else 0
 while pos<len(b) and b[pos] in (9,10,13,32):pos+=1
 return b[pos:pos+5] in (b'<?xml',b'<book')
def digest(path,stem):
 target=stem+'_hashes.json';s=io.owned(['powershell.exe','-NoProfile','-NonInteractive','-File','tools/E850_reference_hash.ps1',str(io.local(path)),str(io.local(target))],stem,20);io.write(stem+'_terminal.json',s)
 if s['returncode']!=0 or s['timeout']:raise ValueError('Independent hash process failed')
 v=io.read(target);assert type(v['bytes'])is int and v['bytes']==io.local(path).stat().st_size
 for k,n in [('MD5',32),('SHA1',40),('SHA256',64)]:assert type(v[k])is str and len(v[k])==n and all(c in '0123456789abcdef' for c in v[k])
 return {k:v[k] for k in ['MD5','SHA1','SHA256']}
