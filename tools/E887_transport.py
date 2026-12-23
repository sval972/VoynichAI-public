"""Strict bounded URL/header/retention controls. No network on import."""
from urllib.parse import urlsplit,urljoin
import hashlib
from tools import E887_io as io
def admit(url,reg):
 if type(url)is not str or not 0<len(url)<=reg['URL_scalar_cap'] or not url.isascii() or any(ord(c)<=32 or ord(c)==127 or c=='\\' for c in url):raise ValueError('URL_SCALARS')
 p=urlsplit(url)
 if p.scheme!='https' or p.username is not None or p.password is not None or p.fragment or p.hostname not in reg['allowed_hosts'] or p.port not in [None,443] or not p.path.startswith('/') or len(p.path)>reg['path_scalar_cap']:raise ValueError('URL_COMPONENTS')
 if p.netloc not in [p.hostname,p.hostname+':443']:raise ValueError('EXACT_HOST_FORM')
 return dict(host=p.hostname,path=p.path,URL_SHA256=hashlib.sha256(url.encode('ascii')).hexdigest())
def next_url(current,location,seen,reg):
 if type(location)is not str or not location or len(location)>reg['URL_scalar_cap']:raise ValueError('LOCATION_TYPE_OR_CAP')
 candidate=urljoin(current,location);admit(candidate,reg)
 if candidate in seen or len(seen)>reg['redirect_cap']:raise ValueError('REDIRECT_CYCLE_OR_CAP')
 return candidate
def headers(items,reg):
 if type(items)is not list or len(items)>reg['header_count_cap']:raise ValueError('HEADER_COUNT')
 d={};total=0
 for pair in items:
  if type(pair)not in [tuple,list] or len(pair)!=2:raise ValueError('HEADER_PAIR')
  k,v=pair
  if type(k)is not str or type(v)is not str or not k or len(k)+len(v)>reg['field_scalar_cap'] or not all(c.isascii() and (c.isalnum() or c in "!#$%&'*+-.^_`|~") for c in k) or any(ord(c)<32 and c!='\t' or ord(c)==127 or 55296<=ord(c)<=57343 for c in v):raise ValueError('HEADER_FIELD')
  total+=len(k.encode('utf8'))+len(v.encode('utf8'))+4
  if total>reg['headers_bytes_cap']:raise ValueError('HEADER_BYTES')
  d.setdefault(k.lower(),[]).append(v)
 for k in ['content-length','transfer-encoding','content-encoding','location','content-type']:
  if len(d.get(k,[]))>1:raise ValueError('DUPLICATE_CRITICAL_HEADER')
 length=None
 if 'content-length'in d:
  v=d['content-length'][0].strip()
  if not v.isascii() or not v.isdecimal() or len(v)>20:raise ValueError('CONTENT_LENGTH')
  length=int(v)
 te=d.get('transfer-encoding',[''])[0].strip().lower()
 if te not in ['','chunked'] or te and length is not None:raise ValueError('TRANSFER_ENCODING_OR_CL_CONFLICT')
 encoding=d.get('content-encoding',['identity'])[0].strip().lower()
 if encoding not in ['','identity']:raise ValueError('CONTENT_ENCODING')
 media=d.get('content-type',[''])[0].split(';',1)[0].strip().lower()
 return dict(content_length=length,transfer_encoding=te,content_encoding=encoding,media=media,location=d.get('location',[None])[0],header_bytes=total,header_count=len(items))
def retain(stream,path,cap,expected_length):
 """At exactly cap, one EOF probe; an excess byte is separate error evidence."""
 path=io.local(path);h=hashlib.sha256();n=0;eof=False;reason=None;error=None;overflow=None
 with path.open('xb') as output:
  while True:
   want=min(65536,cap-n) if n<cap else 1
   try:b=stream.read(want)
   except Exception as e:error=dict(type=type(e).__name__,message_omitted=True);reason='READ_ERROR';break
   if type(b)is not bytes or len(b)>want:reason='READ_PROTOCOL_REFUSED';break
   if not b:eof=True;reason='EOF';break
   if n==cap:
    extra=str(path)+'.overflow.bin'
    with open(extra,'xb') as out:assert out.write(b)==len(b)
    overflow=dict(path=PathRelative(extra),bytes=len(b),SHA256=hashlib.sha256(b).hexdigest());reason='ENTITY_CAP_EXCEEDED';break
   count=output.write(b)
   if count!=len(b):raise OSError('SHORT_WRITE')
   h.update(b);n+=count
  output.flush()
 match=None if expected_length is None else n==expected_length
 if reason=='EOF' and match is False:reason='LENGTH_MISMATCH'
 return dict(path=path.relative_to(io.R).as_posix(),retained_bytes=n,SHA256=h.hexdigest(),complete=reason=='EOF',termination=reason,eof_seen=eof,declared_length_matches=match,expected_length=expected_length,byte_cap=cap,overflow=overflow,error=error,automatic_retry=False,strict_wire_framing_validation_claimed=False)
def PathRelative(s):
 from pathlib import Path
 return Path(s).relative_to(io.R).as_posix()
