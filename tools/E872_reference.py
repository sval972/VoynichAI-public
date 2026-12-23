from pathlib import Path
from tools.E871_reference import classify
import os,csv,io,hashlib
from email.parser import HeaderParser
from tools.LR154_reference import check_scalars

def record_path(profile,name):
 if not isinstance(name,str) or name=='' or name[0]in '/\\' or ':'in name or chr(0)in name:raise ValueError('relative RECORD name')
 root=Path(profile['allowed_payload_root']).resolve();original=Path(profile['direct_site'])/name;p=original.resolve()
 if p!=root and root not in p.parents:raise ValueError('software root boundary')
 cursor=original
 while cursor.resolve()==root or root in cursor.resolve().parents:
  if os.path.lexists(cursor) and (cursor.is_symlink() or getattr(os.lstat(cursor),'st_file_attributes',0)&1024):raise ValueError('reparse path')
  if cursor==cursor.parent:break
  cursor=cursor.parent
 return p

def file_identity(path,cap):
 original=path.stat();n=0;h=hashlib.sha256()
 if not path.is_file() or original.st_size>cap:raise ValueError('file or size bound')
 with path.open('rb') as f:
  while True:
   block=f.read(1048576)
   if not block:break
   n+=len(block)
   if n>cap:raise ValueError('byte bound')
   h.update(block)
 current=path.stat()
 if original.st_size!=current.st_size or original.st_mtime_ns!=current.st_mtime_ns or n!=current.st_size:raise ValueError('changed file')
 return n,h.hexdigest(),current.st_mtime_ns

def declaration(encoded,size,n,digest,self_record):
 if size=='':amount='SIZE_NOT_DECLARED'
 elif len(size)>20 or any(c not in '0123456789' for c in size):amount='MALFORMED_DECLARED_SIZE'
 else:
  value=0
  for c in size:value=value*10+ord(c)-48
  amount='DECLARED_SIZE_MATCH' if value==n else 'DECLARED_SIZE_MISMATCH'
 if encoded=='':status='RECORD_SELF_HASH_NOT_DECLARED' if self_record else 'UNKNOWN_DECLARED_HASH_MISSING'
 elif encoded[:7]!='sha256=':status='UNSUPPORTED_DECLARED_HASH_CURRENT_BYTES_ONLY'
 else:
  text=encoded[7:];alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';decoded=bytearray();acc=bits=0;valid=len(text)==43 and all(c in alphabet for c in text)
  if valid:
   for c in text:
    acc=(acc<<6)|alphabet.index(c);bits+=6
    while bits>=8:bits-=8;decoded.append((acc>>bits)&255)
   valid=len(decoded)==32 and bits==2 and acc&3==0
  status='MALFORMED_DECLARED_HASH' if not valid else 'DECLARED_SHA256_MATCH' if decoded.hex()==digest else 'DECLARED_SHA256_MISMATCH'
 return status,amount

def canon(s):
 pieces=[];part=''
 for c in s.lower()+'-':
  if c in '-_.':
   if part:pieces.append(part);part=''
  else:part+=c
 return '-'.join(pieces)

def snapshot(data):
 if len(data['profiles'])not in range(1,32):raise ValueError('profile count')
 limits=data['limits'];unique={};profiles=[];byte_total=row_total=raw_total=0
 if any(type(limits[k])!=int or limits[k]<1 or limits[k]>maximum for k,maximum in [('files',40000),('bytes',8589934592),('rows_per_profile',40000),('total_rows',100000)]):raise ValueError('limit values')
 for index,profile in enumerate(data['profiles']):
  documents={}
  for label,maximum in [('METADATA',2097152),('RECORD',16777216)]:
   document=record_path(profile,os.path.relpath(profile[label+'_path'],profile['direct_site']))
   if document.stat().st_size>maximum:raise ValueError('raw document length before read')
   b=document.read_bytes();raw_total+=len(b)
   if len(b)>maximum or raw_total>67108864 or hashlib.sha256(b).hexdigest()!=profile[label+'_SHA256']:raise ValueError('document identity/bound')
   documents[label]=b
  headers=HeaderParser().parsestr(check_scalars(documents['METADATA'].decode('utf-8',errors='strict')))
  if len(headers.get_all('Name',[]))!=1 or len(headers.get_all('Version',[]))!=1 or canon(headers['Name'])!=profile['name'] or headers['Version']!=profile['version']:raise ValueError('distribution identity')
  literal=list(csv.reader(io.StringIO(check_scalars(documents['RECORD'].decode('utf8',errors='strict')),newline=''),strict=True))
  if len(literal)>limits['rows_per_profile']:raise ValueError('row count')
  records=[];seen={}
  for ordinal,fields in enumerate(literal):
   row_total+=1
   if row_total>limits['total_rows'] or len(fields)!=3 or any(len(s)>16384 for s in fields):raise ValueError('row structure/bounds')
   name,encoded,size=fields;lexical=classify(profile['direct_site'],profile['allowed_payload_root'],name);excluded=lexical['generated_bytecode'];duplicate=seen[name] if name in seen else None
   if lexical['classification']=='INVALID_PATH' or (not excluded and lexical['classification']!='IN_ROOT'):raise ValueError('non-cache lexical boundary or invalid path')
   if name not in seen:seen[name]=ordinal
   if excluded:p=None;n=digest=None;status=amount='EXCLUDED_GENERATED_BYTECODE'
   else:
    p=record_path(profile,name);key=p.as_posix().casefold()
    remaining=limits['bytes']-byte_total+(unique[key]['bytes'] if key in unique else 0);n,digest,mtime=file_identity(p,remaining)
    if key in unique:
     if unique[key]['bytes']!=n or unique[key]['SHA256']!=digest:raise ValueError('alias changed')
    else:unique[key]={'path':p.as_posix(),'bytes':n,'SHA256':digest};byte_total+=n
    if len(unique)>limits['files'] or byte_total>limits['bytes']:raise ValueError('file/byte count')
    status,amount=declaration(encoded,size,n,digest,p==Path(profile['RECORD_path']).resolve())
   records.append({'record_row_index':ordinal,'RECORD_name':name,'declared_hash':encoded,'declared_size':size,'resolved_path':None if excluded else p.as_posix(),'lexical_normalized_path':lexical['normalized_path'],'lexical_path_classification':lexical['classification'],'duplicate_literal_first_index':duplicate,'excluded_generated_bytecode':excluded,'bytes':n,'SHA256':digest,'declared_hash_status':status,'declared_size_status':amount})
  profiles.append({'index':index,'name':profile['name'],'version':profile['version'],'METADATA_SHA256':profile['METADATA_SHA256'],'RECORD_SHA256':profile['RECORD_SHA256'],'rows':records})
 fixed=data.get('fixed_overlay');problems=[]
 if fixed is not None:
  root=Path(fixed['site']).resolve();required={row['path']:row for row in fixed['files']};names=[]
  for directory,subdirs,files in os.walk(root,followlinks=False):
   for name in subdirs+files:
    path=Path(directory)/name
    if getattr(os.lstat(path),'st_file_attributes',0)&1024 or path.is_symlink():raise ValueError('fixed overlay reparse')
   for name in files:names.append((Path(directory)/name).relative_to(root).as_posix())
  if set(names)!=set(required):problems.append('OVERLAY_FILE_SET_DIFFERENCE')
  for name,row in sorted(required.items()):
   key=(root/name).resolve().as_posix().casefold();current=unique.get(key)
   if current is None or (current['bytes'],current['SHA256'])!=(row['bytes'],row['SHA256']):problems.append('OVERLAY_IDENTITY_DIFFERENCE:'+name)
 return {'profiles':profiles,'unique_files':[unique[k] for k in sorted(unique)],'unique_resolved_payload_paths':len(unique),'total_unique_payload_bytes':byte_total,'total_literal_RECORD_rows':row_total,'current_byte_identity_only_not_publisher_integrity':True,'fixed_overlay_match':not problems,'fixed_overlay_issues':problems}
