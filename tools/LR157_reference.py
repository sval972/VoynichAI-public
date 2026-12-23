import hashlib
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
PIN='ce901ab3c6a913f9e9ef94ce6d27761069f4f01c';NAMES=('README.md','open_clip_config.json');EXPECTED=tuple('https://huggingface.co/imageomics/bioclip/raw/'+PIN+'/'+n for n in NAMES)
def entity_ready(r,b,i):
 if type(i)!=int or i<0 or i>1 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>(65536 if i==0 else 16384):return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[i] or r.get('resolved_url')!=EXPECTED[i] or r.get('error')is not None or r.get('content_type') not in ('text/plain','text/markdown','application/json','application/octet-stream'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete')is True and s.get('eof_seen')is True and s.get('termination')=='eof' and s.get('exception')is None and (s.get('declared_length_matches')is True or s.get('declared_length_matches')is None)
def inspect(raw,i):
 text=raw.decode('utf-8',errors='strict');check_scalars(text);prefix=text.lstrip('\ufeff \t\r\n').lower()
 if prefix[:14]=='<!doctype html' or prefix[:5]=='<html':raise ValueError('HTML')
 for c in text:
  n=ord(c)
  if n<32 and n not in (9,10,13) or 127<=n<=159 or n in (8234,8235,8236,8237,8238,8294,8295,8296,8297):raise ValueError('display control')
 config=check_scalars(decode(raw)) if i==1 else None
 if i==1 and not isinstance(config,dict):raise ValueError('config object')
 return dict(name=NAMES[i],pin=PIN,bytes=len(raw),SHA256=hashlib.sha256(raw).hexdigest(),scalars=len(text),config_object=config)
def analyze(r,b,i):
 if not entity_ready(r,b,i):return dict(ready=False,reason='HTTP_OR_TRANSFER_NOT_READY',projection=None)
 try:v=inspect(b,i)
 except (ValueError,UnicodeError,RecursionError,OverflowError,TypeError):return dict(ready=False,reason='DOCUMENT_NOT_READY',projection=None)
 return dict(ready=True,reason='PINNED_DOCUMENT_BYTES_ONLY',projection=v)
