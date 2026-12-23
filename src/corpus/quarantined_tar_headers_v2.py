"""Registered v2: permit only a zero-size single-slash root directory; no extraction."""
from pathlib import PurePosixPath
import hashlib
MAX_ARCHIVE=8000000

def _number(field):
 if field and field[0]&128:raise ValueError('Unsupported base256 numeric header')
 s=field.rstrip(b'\0 ').lstrip(b' ')
 if not s:return 0
 if any(c not in b'01234567' for c in s):raise ValueError('Octal header number required')
 return int(s,8)

def _name(field):
 raw=field.split(b'\0',1)[0]
 try:return raw.decode('ascii')
 except UnicodeDecodeError as e:raise ValueError('ASCII source-member header required') from e

def inspect_tar(data):
 if not isinstance(data,bytes) or not 1024<=len(data)<=MAX_ARCHIVE or len(data)%512:raise ValueError('Bounded512-byte archive required')
 members=[];offset=0
 while offset+512<=len(data):
  header=data[offset:offset+512]
  if header==b'\0'*512:
   if offset+1024>len(data) or data[offset+512:offset+1024]!=b'\0'*512 or any(data[offset:]):raise ValueError('Two zero terminators and zero trailer required')
   return members
  expected=_number(header[148:156]);actual=sum(header[:148])+8*32+sum(header[156:])
  if expected!=actual:raise ValueError('Tar header checksum mismatch')
  name=_name(header[:100]);prefix=_name(header[345:500]) if header[257:263]==b'ustar\0' else '';name=prefix+'/'+name if prefix else name;parts=PurePosixPath(name).parts
  kind=header[156:157];size=_number(header[124:136])
  root_directory_only=name=='/' and kind==b'5' and size==0
  if not name or (PurePosixPath(name).is_absolute() and not root_directory_only) or '..' in parts or '\\' in name or ':' in name:raise ValueError('Safe relative member path required')
  kind=header[156:157];size=_number(header[124:136]);mtime=_number(header[136:148]);mode=_number(header[100:108]);payload=offset+512;end=payload+size
  if kind not in (b'0',b'\0',b'5') or size>1048576 or end>len(data) or (kind==b'5' and size):raise ValueError('Bounded regular-file/directory member required; extensions not discarded')
  record=dict(name=name.rstrip('/') if kind==b'5' else name,raw_name=name,size=size,header_offset=offset,payload_offset=payload,mtime=mtime,mode=mode,type='directory' if kind==b'5' else 'regular',payload_sha256=hashlib.sha256(data[payload:end]).hexdigest() if kind!=b'5' else None);members.append(record)
  if len(members)>1000:raise ValueError('Member bound exceeded')
  offset=payload+512*((size+511)//512)
 raise ValueError('Missing zero archive terminators')
