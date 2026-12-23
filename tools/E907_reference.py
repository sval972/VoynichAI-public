"""Byte-check interpretation B; independent route/header logic and file_digest API."""
from pathlib import Path
import hashlib,urllib.parse
def digest(p):
 path=Path(p)
 if not path.is_file():return None
 hashes={}
 for alg in ('sha256','md5','sha1'):
  with path.open('rb')as f:hashes[alg]=hashlib.file_digest(f,alg).hexdigest()
 return {'bytes':path.stat().st_size,**hashes}
def redirect(location,name):
 if not isinstance(location,str)or len(location)==0 or len(location)>2048:return False
 if any(ord(c)>127 or ord(c)<33 or ord(c)==127 or c in '%\\?#@'for c in location):return False
 try:u=urllib.parse.urlsplit(location)
 except ValueError:return False
 if u.scheme!='https'or not u.netloc or u.netloc!=u.hostname or ':'in u.netloc:return False
 host=u.netloc
 if len(host)>253 or host!=host.lower()or not(host=='archive.org'or host.endswith('.archive.org')):return False
 for label in host.split('.'):
  if not 1<=len(label)<=63 or not label[0].isalnum()or not label[-1].isalnum()or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789-'for c in label):return False
 parts=u.path.split('/')[1:]
 if len(parts)==4:
  if not 1<=len(parts[0])<=6 or any(c not in '0123456789'for c in parts[0]):return False
  parts=parts[1:]
 return parts==['items','americanmedicina00mill',name]
def inspect(expected,receipt,d,index):
 if receipt is None:return dict(index=index,started=False,raw=d,transport_ready=False,source_match=False,admitted=False)
 if not isinstance(receipt,dict)or type(receipt.get('index'))!=int or receipt['index']!=index or receipt.get('URL')!=expected['URL']:raise ValueError('identity')
 actual_n=0 if d is None else d['bytes'];actual_hash=None if d is None else d['sha256']
 if type(receipt.get('retained_bytes'))!=int or receipt['retained_bytes']!=actual_n or receipt.get('retained_SHA256')!=actual_hash:raise ValueError('retention')
 rows=receipt.get('steps');calls=receipt.get('attempts_recorded')
 if not isinstance(rows,list)or len(rows)>2 or type(calls)!=int or calls<0 or calls>2 or len(rows)>calls:raise ValueError('calls')
 if any(type(receipt.get(k))!=bool for k in ('success','complete','EOF','over_cap_observed')):raise ValueError('flags')
 okay=True;url=expected['URL'];last=None
 for pos,row in enumerate(rows):
  if not isinstance(row,dict)or type(row.get('status'))!=int or not isinstance(row.get('headers'),list):raise ValueError('row')
  okay=okay and row.get('requested_url')==url and row.get('resolved_url')==url
  headers={}
  for pair in row['headers']:
   if not isinstance(pair,list)or len(pair)!=2 or not all(isinstance(v,str)for v in pair):raise ValueError('headers')
   headers.setdefault(pair[0].lower(),[]).append(pair[1])
  if pos+1<len(rows):
   locations=headers.get('location',[])
   valid=pos==0 and row['status']in (301,302,303,307,308)and len(locations)==1 and redirect(locations[0],expected['descriptor']['name'])
   okay=okay and valid;url=locations[0]if valid else None
  last=(row,headers)
 terminal=False
 if last:
  row,h=last
  ctype=h.get('content-type',['text/plain'])[0].split(';')[0].strip().lower()
  enc=h.get('content-encoding',['identity'])[0].lower();ls=h.get('content-length',[])
  length=len(ls)==0 or len(ls)==1 and bool(ls[0])and all(c in '0123456789'for c in ls[0])and int(ls[0])==int(expected['descriptor']['size'])
  mimes=('application/pdf','application/octet-stream')if index==0 else('application/xml','text/xml','application/octet-stream')
  terminal=row['status']==200 and ctype in mimes and enc in ('','identity')and length
 wanted=int(expected['descriptor']['size']);full=d is not None and d['bytes']==wanted
 stream=receipt.get('stream_hashes')
 matching_stream=full and isinstance(stream,dict)and all(stream.get(k)==d[k]for k in ('sha256','md5','sha1'))and receipt.get('retained_SHA256')==d['sha256']and receipt.get('entity_bytes')==wanted and receipt.get('retained_bytes')==wanted
 transport=okay and terminal and calls==len(rows)and receipt['complete']and receipt['EOF']and not receipt['over_cap_observed']and matching_stream
 matches=full and d['md5']==expected['descriptor']['md5']and d['sha1']==expected['descriptor']['sha1']
 admit=transport and matches and receipt['success']and receipt.get('provider_checksum_match')is True and receipt.get('error_type')is None
 return dict(index=index,started=True,raw=d,transport_ready=bool(transport),source_match=bool(matches),admitted=bool(admit))
