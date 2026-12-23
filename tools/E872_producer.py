from pathlib import Path
from tools.E871_producer import classify
import os,hashlib,csv,io,re,base64,binascii
from email.parser import Parser
from tools.E844_io import scalar

def record_path(profile,name):
 if type(name)is not str or not name or name.startswith(('/','\\')) or ':'in name or '\x00'in name:raise ValueError('relative installed RECORD path')
 root=Path(profile['allowed_payload_root']).resolve();requested=Path(profile['direct_site'])/name;resolved=requested.resolve()
 if not resolved.is_relative_to(root):raise ValueError('outside exact software payload root')
 for p in [requested,*requested.parents]:
  if not p.resolve().is_relative_to(root):break
  if os.path.lexists(p) and (p.is_symlink() or getattr(os.lstat(p),'st_file_attributes',0)&0x400):raise ValueError('payload reparse point')
 return resolved

def file_identity(path,cap):
 before=path.stat()
 if not path.is_file() or before.st_size>cap:raise ValueError('payload file/cap')
 h=hashlib.sha256();n=0
 with path.open('rb') as stream:
  while block:=stream.read(8*1024*1024):
   n+=len(block)
   if n>cap:raise ValueError('payload byte cap')
   h.update(block)
 after=path.stat()
 if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns) or n!=before.st_size:raise ValueError('payload changed during snapshot')
 return n,h.hexdigest(),after.st_mtime_ns

def declaration(encoded,size,n,digest,self_record):
 if size=='':size_status='SIZE_NOT_DECLARED'
 elif len(size)>20 or re.fullmatch('[0-9]+',size)is None:size_status='MALFORMED_DECLARED_SIZE'
 else:size_status='DECLARED_SIZE_MATCH' if int(size)==n else 'DECLARED_SIZE_MISMATCH'
 if encoded=='':hash_status='RECORD_SELF_HASH_NOT_DECLARED' if self_record else 'UNKNOWN_DECLARED_HASH_MISSING'
 elif not encoded.startswith('sha256='):hash_status='UNSUPPORTED_DECLARED_HASH_CURRENT_BYTES_ONLY'
 else:
  payload=encoded[7:]
  try:
   if re.fullmatch('[A-Za-z0-9_-]{43}',payload)is None:raise ValueError('hash alphabet')
   decoded=base64.b64decode(payload+'=',altchars=b'-_',validate=True)
   if len(decoded)!=32 or base64.urlsafe_b64encode(decoded).rstrip(b'=').decode()!=payload:raise ValueError('canonical hash')
  except (ValueError,binascii.Error):hash_status='MALFORMED_DECLARED_HASH'
  else:hash_status='DECLARED_SHA256_MATCH' if decoded.hex()==digest else 'DECLARED_SHA256_MISMATCH'
 return hash_status,size_status

def snapshot(data):
 profiles=data['profiles'];limits=data['limits'];unique={};cache={};out=[];total=rows_total=raw_total=0
 if not 1<=len(profiles)<=31:raise ValueError('profile cap')
 if any(type(limits[k])is not int or not 0<limits[k]<=v for k,v in [('files',40000),('bytes',8589934592),('rows_per_profile',40000),('total_rows',100000)]):raise ValueError('inventory limit schema')
 for index,profile in enumerate(profiles):
  docs={}
  for label,cap in [('METADATA',2**21),('RECORD',2**24)]:
   path=record_path(profile,os.path.relpath(profile[label+'_path'],profile['direct_site']))
   if path.stat().st_size>cap:raise ValueError('raw document size before read')
   b=path.read_bytes();raw_total+=len(b)
   if len(b)>cap or raw_total>2**26 or hashlib.sha256(b).hexdigest()!=profile[label+'_SHA256']:raise ValueError('frozen raw document identity/bound')
   docs[label]=b
  metadata=Parser().parsestr(scalar(docs['METADATA'].decode('utf8',errors='strict')),headersonly=True);canon=lambda s:re.sub('[-_.]+','-',s).lower()
  if len(metadata.get_all('Name',[]))!=1 or len(metadata.get_all('Version',[]))!=1 or canon(metadata['Name'])!=profile['name'] or metadata['Version']!=profile['version']:raise ValueError('frozen distribution identity')
  records=[];seen={};rawrows=list(csv.reader(io.StringIO(scalar(docs['RECORD'].decode('utf8',errors='strict')),newline=''),strict=True))
  if len(rawrows)>limits['rows_per_profile']:raise ValueError('profile row cap')
  for ordinal,fields in enumerate(rawrows):
   rows_total+=1
   if rows_total>limits['total_rows'] or len(fields)!=3 or any(len(v)>16384 for v in fields):raise ValueError('RECORD schema/row cap')
   name,encoded,size=fields;lexical=classify(profile['direct_site'],profile['allowed_payload_root'],name);excluded=lexical['generated_bytecode'];duplicate=seen.get(name);seen.setdefault(name,ordinal)
   if lexical['classification']=='INVALID_PATH' or (not excluded and lexical['classification']!='IN_ROOT'):raise ValueError('invalid or outside non-cache lexical path')
   if excluded:path=None;n=digest=None;hash_status=size_status='EXCLUDED_GENERATED_BYTECODE'
   else:
    path=record_path(profile,name);key=path.as_posix().casefold()
    if key not in cache:
     n,digest,mtime=file_identity(path,limits['bytes']-total);cache[key]=(n,digest,mtime);total+=n;unique[key]=dict(path=path.as_posix(),bytes=n,SHA256=digest)
     if len(unique)>limits['files'] or total>limits['bytes']:raise ValueError('unique file/byte cap')
    else:
     n,digest,mtime=cache[key];stat=path.stat()
     if stat.st_size!=n or stat.st_mtime_ns!=mtime:raise ValueError('aliased payload changed')
    hash_status,size_status=declaration(encoded,size,n,digest,path==Path(profile['RECORD_path']).resolve())
   records.append(dict(record_row_index=ordinal,RECORD_name=name,declared_hash=encoded,declared_size=size,resolved_path=None if excluded else path.as_posix(),lexical_normalized_path=lexical['normalized_path'],lexical_path_classification=lexical['classification'],duplicate_literal_first_index=duplicate,excluded_generated_bytecode=excluded,bytes=n,SHA256=digest,declared_hash_status=hash_status,declared_size_status=size_status))
  out.append(dict(index=index,name=profile['name'],version=profile['version'],METADATA_SHA256=profile['METADATA_SHA256'],RECORD_SHA256=profile['RECORD_SHA256'],rows=records))
 fixed=data.get('fixed_overlay');overlay_issues=[]
 if fixed is not None:
  site=Path(fixed['site']).resolve();expected={f['path']:f for f in fixed['files']};actual=[]
  for top,dirs,files in os.walk(site,followlinks=False):
   for basename in dirs+files:
    p=Path(top)/basename
    if p.is_symlink() or getattr(os.lstat(p),'st_file_attributes',0)&0x400:raise ValueError('fixed overlay reparse')
   actual.extend((Path(top)/n).relative_to(site).as_posix() for n in files)
  if set(actual)!=set(expected):overlay_issues.append('OVERLAY_FILE_SET_DIFFERENCE')
  for name,f in sorted(expected.items()):
   current=unique.get((site/name).resolve().as_posix().casefold())
   if current is None or current['bytes']!=f['bytes'] or current['SHA256']!=f['SHA256']:overlay_issues.append('OVERLAY_IDENTITY_DIFFERENCE:'+name)
 return dict(profiles=out,unique_files=[unique[k] for k in sorted(unique)],unique_resolved_payload_paths=len(unique),total_unique_payload_bytes=total,total_literal_RECORD_rows=rows_total,current_byte_identity_only_not_publisher_integrity=True,fixed_overlay_match=not overlay_issues,fixed_overlay_issues=overlay_issues)
