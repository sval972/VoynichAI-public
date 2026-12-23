import struct,zlib,binascii,hashlib,base64,csv,io
DIST='open_clip_torch-2.24.0.dist-info';CODE=['open_clip/__init__.py','open_clip/factory.py','open_clip/transform.py','open_clip/tokenizer.py','open_clip/model.py','open_clip/pretrained.py']
def name_check(s):
 if not isinstance(s,str) or not 0<len(s)<=256 or any(ord(c)<32 or ord(c)>126 for c in s) or s[0]=='/' or ':'in s or '\\'in s:raise ValueError('name')
 parts=s.split('/')
 if parts[-1]=='':parts.pop()
 if not parts or any(p in ('','.','..') for p in parts):raise ValueError('path components')
 return s
def check_extra(data):
 rest=data
 while rest:
  if len(rest)<4:raise ValueError('extra incomplete')
  tag=int.from_bytes(rest[:2],'little');n=int.from_bytes(rest[2:4],'little')
  if tag in (1,0x7075) or len(rest)<4+n:raise ValueError('unsupported extra')
  rest=rest[4+n:]
def archive(raw):
 if len(raw)>2**21:raise ValueError('input cap')
 found=[]
 for offset in range(max(0,len(raw)-65557),len(raw)-21):
  if raw[offset:offset+4]!=b'PK\x05\x06':continue
  fields=struct.unpack_from('<HHHHIIH',raw,offset+4)
  if offset+22+fields[6]==len(raw):found.append((offset,fields))
 if len(found)!=1:raise ValueError('EOCD ambiguity/truncation')
 end,e=found[0];disk,startdisk,nlocal,count,cdbytes,cdoff,comment=e
 if disk or startdisk or nlocal!=count or not 1<=count<=2048 or cdbytes==0xffffffff or cdoff==0xffffffff or cdoff+cdbytes!=end:raise ValueError('single classic directory')
 cursor=cdoff;rows=[];blobs={};seen=set();ranges=[];total=0
 for index in range(count):
  if cursor+46>end or raw[cursor:cursor+4]!=b'PK\x01\x02':raise ValueError('central header')
  v=struct.unpack_from('<6H3I5H2I',raw,cursor+4);made,needed,flags,method,clock,date,crc,packed,size,nlen,xlen,clen,volume,iattr,external,local=v
  stop=cursor+46+nlen+xlen+clen
  if stop>end:raise ValueError('central bounds')
  nraw=raw[cursor+46:cursor+46+nlen];name=name_check(nraw.decode('ascii',errors='strict'));extra=raw[cursor+46+nlen:cursor+46+nlen+xlen];cmt=raw[cursor+46+nlen+xlen:stop];check_extra(extra);cursor=stop
  if name.lower()in seen:raise ValueError('duplicate/case collision')
  seen.add(name.lower());isdir=name.endswith('/')
  if needed>20 or volume or flags&~2056 or method not in (0,8) or ((external>>16)&0o170000)==0o120000 or size>2**23 or packed>2**21 or (size>0 and (packed==0 or size>packed*200)):raise ValueError('member bounds/unsupported')
  total+=size
  if total>2**25:raise ValueError('aggregate bound')
  if local+30>cdoff or raw[local:local+4]!=b'PK\x03\x04':raise ValueError('local header')
  lv=struct.unpack_from('<5H3I2H',raw,local+4);lneeded,lflags,lmethod,ltime,ldate,lcrc,lpacked,lsize,lnlen,lxlen=lv
  dataoffset=local+30+lnlen+lxlen;dataend=dataoffset+packed
  if (lneeded,lflags,lmethod)!=(needed,flags,method) or dataend>cdoff or raw[local+30:local+30+lnlen]!=nraw:raise ValueError('local/central mismatch')
  check_extra(raw[local+30+lnlen:dataoffset]);extent=dataend
  if flags&8:
   if lcrc not in (0,crc) or lpacked not in (0,packed) or lsize not in (0,size):raise ValueError('descriptor local fields')
   signed=raw[dataend:dataend+4]==b'PK\x07\x08';offset=dataend+(4 if signed else 0)
   if offset+12>cdoff or struct.unpack_from('<III',raw,offset)!=(crc,packed,size):raise ValueError('data descriptor')
   extent=offset+12
  elif (lcrc,lpacked,lsize)!=(crc,packed,size):raise ValueError('local sizes CRC')
  ranges.append((local,extent));compressed=raw[dataoffset:dataend]
  if method==0:data=compressed
  else:
   decoder=zlib.decompressobj(wbits=-15);data=decoder.decompress(compressed,max_length=size+1)
   if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:raise ValueError('deflate termination')
  if len(data)!=size or binascii.crc32(data)&0xffffffff!=crc or isdir and size:raise ValueError('size/CRC/directory')
  if not isdir:blobs[name]=data
  rows.append(dict(archive_index=index,name=name,raw_name_hex=nraw.hex(),is_directory=isdir,flags=flags,compression=method,CRC32=f'{crc:08x}',compressed_bytes=packed,uncompressed_bytes=size,local_header_offset=local,external_attr=external,made_by_version=made,needed_version=needed,extra_hex=extra.hex(),comment_hex=cmt.hex(),SHA256=hashlib.sha256(data).hexdigest()))
 if cursor!=end:raise ValueError('central size/count coverage')
 cursor=0
 for start,stop in sorted(ranges):
  if start!=cursor or stop<start:raise ValueError('overlap/gap')
  cursor=stop
 if cursor!=cdoff:raise ValueError('local coverage')
 return rows,blobs,dict(central_directory_bytes=cdbytes,central_directory_offset=cdoff,archive_comment_hex=raw[end+22:].hex())
def record(blobs):
 path=DIST+'/RECORD'
 if path not in blobs:raise ValueError('missing RECORD')
 records={}
 for fields in csv.reader(io.StringIO(blobs[path].decode('utf-8',errors='strict'),newline='')):
  if len(fields)!=3 or len(records)>=2048:raise ValueError('RECORD fieldcount/cap')
  name,encoded,amount=fields;name_check(name)
  if name in records or name not in blobs:raise ValueError('RECORD path')
  if name==path:
   if encoded!='' or amount!='':raise ValueError('RECORD self')
  else:
   if not 1<=len(amount)<=10 or any(c not in '0123456789' for c in amount) or int(amount)!=len(blobs[name]):raise ValueError('RECORD size')
   if encoded[:7]!='sha256=' or len(encoded)!=50 or any(c not in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_' for c in encoded[7:]):raise ValueError('RECORD digest encoding')
   digest=base64.urlsafe_b64decode(encoded[7:]+'=')
   if len(digest)!=32 or digest.hex()!=hashlib.sha256(blobs[name]).hexdigest() or base64.urlsafe_b64encode(digest).decode().rstrip('=')!=encoded[7:]:raise ValueError('RECORD digest')
  records[name]={'path':name,'declared_hash':encoded,'declared_size':amount}
 if len(records)!=len(blobs) or set(records)!=set(blobs):raise ValueError('RECORD coverage')
 return [records[n] for n in sorted(records)]
def metadata(blobs):
 from email.parser import HeaderParser
 from tools.LR154_reference import check_scalars
 sets={'METADATA':['Name','Version','Requires-Python','Requires-Dist','License','License-File','Classifier'],'WHEEL':['Wheel-Version','Root-Is-Purelib','Tag','Generator']};out={}
 for kind,keys in sets.items():
  data=blobs.get(DIST+'/'+kind)
  if data is None or len(data)>2**16:raise ValueError('required metadata')
  msg=HeaderParser().parsestr(check_scalars(data.decode('utf8',errors='strict')));headers={k:msg.get_all(k,[]) for k in keys}
  if any(len(v)>128 or any(len(s)>4096 for s in v) for v in headers.values()):raise ValueError('header caps')
  out[kind]={'headers':headers,'header_presence':{k:k in msg for k in keys},'parser_normalization_not_byte_verbatim':True,'description_body_not_reviewed':True}
 m=out['METADATA']['headers'];w=out['WHEEL']['headers'];alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
 if len(m['Name'])!=1:raise ValueError('name count')
 name=m['Name'][0]
 if not name or name[0]not in alpha or any(c not in alpha+'._-' for c in name):raise ValueError('ASCIIpackage name')
 parts=[];current=''
 for c in name.lower()+'-':
  if c in '._-':
   if current:parts.append(current);current=''
  else:current+=c
 if name[-1]not in alpha or '-'.join(parts)!='open-clip-torch' or m['Version']!=['2.24.0'] or w['Wheel-Version']!=['1.0'] or w['Root-Is-Purelib']!=['true'] or w['Tag']!=['py3-none-any']:raise ValueError('version/tagidentity')
 data=blobs.get(DIST+'/LICENSE')
 if data is None:out['LICENSE']={'present':False,'text':None,'unknown':'EXACT_LICENSE_PATH_MISSING_NO_ALTERNATE'}
 else:
  if len(data)>2**14:raise ValueError('license cap')
  out['LICENSE']={'present':True,'text':check_scalars(data.decode('utf8',errors='strict')),'unknown':None}
 return out
def inspect(raw):
 rows,blobs,layout=archive(raw);records=record(blobs);meta=metadata(blobs);roots={}
 for row in rows:
  root=row['name'].partition('/')[0];roots[root]=roots.get(root,0)+1
 code=[]
 for path in CODE:
  data=blobs.get(path);code.append({'path':path,'present':data is not None,'bytes':len(data) if data is not None else None,'SHA256':hashlib.sha256(data).hexdigest() if data is not None else None,'byte_line_count':len(data.splitlines()) if data is not None else None,'body_semantically_unreviewed':True})
 hooks=[x['name'] for x in rows if x['name'].endswith('.pth') or x['name'].endswith('/entry_points.txt') or '.data/scripts/'in x['name']]
 return dict(member_count=len(rows),non_directory_files=len(blobs),uncompressed_total_bytes=sum(len(b) for b in blobs.values()),members=rows,layout=layout,RECORD_entries=records,RECORD_all_files_verified=True,metadata=meta,root_namespace_counts=roots,fixed_code_paths=code,unreviewed_entrypoint_hook_locators=hooks,no_AST_code_review_extraction_install_model_or_native=True)
