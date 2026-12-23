"""Separate JSON/identity/base64 decoder; digest is delegated to read-only Git."""
import base64,re,hashlib
from tools.E781_reference import decode
from tools import LR155_io as io
EXPECTED=tuple('https://api.github.com/repos/Imageomics/bioclip/'+route+'?ref=fe4bd610759e03a4235dd5ff4651e5c6ed37f41a' for route in ('readme','license'))
PIN='fe4bd610759e03a4235dd5ff4651e5c6ed37f41a'

def entity_ready(r,b,i):
 if type(i)!=int or i<0 or i>1 or not isinstance(r,dict) or not isinstance(b,bytes) or len(b)>512*1024:return False
 if type(r.get('status'))!=int or r['status']!=200 or r.get('url')!=EXPECTED[i] or r.get('resolved_url')!=EXPECTED[i] or r.get('error') is not None or r.get('content_type') not in ('application/json','application/vnd.github+json'):return False
 e=r.get('content_encoding','identity');s=r.get('stream')
 return isinstance(e,str) and e.lower() in ('','identity') and isinstance(s,dict) and s.get('complete') is True and s.get('eof_seen') is True and s.get('termination')=='eof' and s.get('exception') is None and (s.get('declared_length_matches') is True or s.get('declared_length_matches') is None)

def unpack(b,i):
 x=decode(b)
 if not isinstance(x,dict):raise ValueError('file object')
 n=x.get('name');oid=x.get('sha');size=x.get('size')
 if not isinstance(n,str) or not 1<=len(n)<=128 or not n[0].isascii() or not n[0].isalnum() or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_.-' for c in n):raise ValueError('basename')
 if i==0:
  parts=n.split('.',1)
  if parts[0].lower()!='readme' or len(parts)==2 and (not parts[1] or any(c not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-' for c in parts[1])):raise ValueError('readme')
 if x.get('type')!='file' or x.get('path')!=n or x.get('encoding')!='base64' or type(size)!=int or size<0 or size>65536:raise ValueError('file fields')
 if not isinstance(oid,str) or len(oid)!=40 or any(c not in '0123456789abcdef' for c in oid):raise ValueError('oid')
 if x.get('html_url')!='https://github.com/Imageomics/bioclip/blob/'+PIN+'/'+n or x.get('git_url')!='https://api.github.com/repos/Imageomics/bioclip/git/blobs/'+oid:raise ValueError('links')
 encoded=x.get('content')
 if not isinstance(encoded,str):raise ValueError('content')
 body=base64.b64decode(''.join(c for c in encoded if c not in '\r\n'),validate=True)
 text=body.decode('utf-8',errors='strict')
 if len(body)!=size or any(0xd800<=ord(c)<=0xdfff for c in text):raise ValueError('size/scalars')
 return dict(name=n,bytes=size,git_blob_OID=oid,SHA256=hashlib.sha256(body).hexdigest(),pin=PIN),body

def check_blob(b,i,stem):
 meta,body=unpack(b,i);path=stem+'_reference_document.txt';io.local(path).open('xb').write(body)
 fmt=io.owned(['git','rev-parse','--show-object-format'],stem+'_object_format',20);io.write(stem+'_object_format_terminal.json',fmt)
 if fmt['returncode']!=0 or fmt['timeout'] or fmt['stdout'].strip()!='sha1':raise ValueError('git object format')
 g=io.owned(['git','hash-object','--no-filters',str(io.local(path))],stem+'_git_digest',20);io.write(stem+'_git_digest_terminal.json',g)
 if g['returncode']!=0 or g['timeout'] or g['stdout'].strip()!=meta['git_blob_OID']:raise ValueError('independent Git blob digest')
 return meta,body
