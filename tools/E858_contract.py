import io as bytesio,zipfile,struct,zlib,binascii,hashlib,csv,base64,re,stat
DIST='open_clip_torch-2.24.0.dist-info';CODE=['open_clip/'+n for n in ['__init__.py','factory.py','transform.py','tokenizer.py','model.py','pretrained.py']]
def safe_name(name):
 if type(name)is not str or not name or len(name.encode('ascii',errors='strict'))>256 or any(ord(c)<32 or ord(c)==127 for c in name) or '\\'in name or ':'in name or name.startswith('/'):raise ValueError('literal unsafe name')
 parts=name[:-1].split('/') if name.endswith('/') else name.split('/')
 if any(x in ['', '.', '..'] for x in parts):raise ValueError('literal path components')
 return name
def extra(data):
 pos=0
 while pos<len(data):
  if pos+4>len(data):raise ValueError('extra header')
  tag,n=struct.unpack_from('<HH',data,pos);pos+=4
  if pos+n>len(data) or tag in [1,0x7075]:raise ValueError('unsupported/truncated extra')
  pos+=n
def eocd(raw):
 candidates=[]
 for pos in range(max(0,len(raw)-65557),max(0,len(raw)-21)):
  if raw[pos:pos+4]==b'PK\x05\x06':
   v=struct.unpack_from('<4s4H2IH',raw,pos)
   if pos+22+v[-1]==len(raw):candidates.append((pos,v))
 if len(candidates)!=1:raise ValueError('one complete EOCD')
 pos,v=candidates[0]
 if v[1]!=0 or v[2]!=0 or v[3]!=v[4] or not 1<=v[4]<=2048 or v[5]==0xffffffff or v[6]==0xffffffff or v[6]+v[5]!=pos:raise ValueError('classic single disk bounds')
 return pos,v
def payload(raw,offset,size,method,expected,crc):
 data=raw[offset:offset+size]
 if len(data)!=size:raise ValueError('compressed bounds')
 if method==0:result=data
 else:
  d=zlib.decompressobj(-15);result=d.decompress(data,expected+1)
  if not d.eof or d.unused_data or d.unconsumed_tail:raise ValueError('DEFLATE complete stream')
 if len(result)!=expected or binascii.crc32(result)&0xffffffff!=crc:raise ValueError('size/CRC')
 return result
def archive(raw):
 if len(raw)>2097152:raise ValueError('archive cap')
 end,ev=eocd(raw);rows=[];blobs={};names=set();total=0;extents=[]
 with zipfile.ZipFile(bytesio.BytesIO(raw)) as z:
  infos=z.infolist()
  if len(infos)!=ev[4] or z.start_dir!=ev[6]:raise ValueError('directory count/offset')
  for index,f in enumerate(infos):
   name=safe_name(f.orig_filename)
   if name!=f.filename or name.lower()in names:raise ValueError('normalization/case collision')
   names.add(name.lower());isdir=f.is_dir();mode=stat.S_IFMT(f.external_attr>>16)
   if mode==stat.S_IFLNK or f.volume!=0 or f.reserved!=0 or f.flag_bits&~0x808 or f.compress_type not in [0,8] or f.extract_version>20 or f.file_size>8388608 or f.compress_size>2097152 or f.file_size and (not f.compress_size or f.file_size>200*f.compress_size):raise ValueError('unsupported/bounded member')
   extra(f.extra);total+=f.file_size
   if total>33554432:raise ValueError('aggregate cap')
   pos=f.header_offset
   if pos<0 or pos+30>ev[6]:raise ValueError('local header bounds')
   h=struct.unpack_from('<4s5H3I2H',raw,pos)
   if h[0]!=b'PK\x03\x04' or h[1]!=f.extract_version or h[2]!=f.flag_bits or h[3]!=f.compress_type:raise ValueError('local/central header')
   namelen,extralen=h[9:11];dataoff=pos+30+namelen+extralen
   if dataoff+f.compress_size>ev[6] or raw[pos+30:pos+30+namelen]!=name.encode('ascii'):raise ValueError('local name/data')
   extra(raw[pos+30+namelen:dataoff]);stop=dataoff+f.compress_size
   if f.flag_bits&8:
    if any(v not in [0,w] for v,w in zip(h[6:9],[f.CRC,f.compress_size,f.file_size])):raise ValueError('descriptor local values')
    ds=4 if raw[stop:stop+4]==b'PK\x07\x08' else 0
    if stop+ds+12>ev[6] or struct.unpack_from('<III',raw,stop+ds)!=(f.CRC,f.compress_size,f.file_size):raise ValueError('descriptor values')
    stop+=ds+12
   elif h[6:9]!=(f.CRC,f.compress_size,f.file_size):raise ValueError('local declared values')
   extents.append((pos,stop));data=payload(raw,dataoff,f.compress_size,f.compress_type,f.file_size,f.CRC)
   with z.open(f) as stream:
    if stream.read(f.file_size+1)!=data:raise ValueError('stdlib payload disagreement')
   if isdir and data:raise ValueError('nonempty directory')
   if not isdir:blobs[name]=data
   rows.append(dict(archive_index=index,name=name,raw_name_hex=name.encode('ascii').hex(),is_directory=isdir,flags=f.flag_bits,compression=f.compress_type,CRC32=format(f.CRC,'08x'),compressed_bytes=f.compress_size,uncompressed_bytes=f.file_size,local_header_offset=f.header_offset,external_attr=f.external_attr,made_by_version=f.create_system*256+f.create_version,needed_version=f.extract_version,extra_hex=f.extra.hex(),comment_hex=f.comment.hex(),SHA256=hashlib.sha256(data).hexdigest()))
 cursor=0
 for lo,hi in sorted(extents):
  if lo!=cursor or hi<lo:raise ValueError('local overlap/gap')
  cursor=hi
 if cursor!=ev[6]:raise ValueError('local extent end')
 return rows,blobs,dict(central_directory_bytes=ev[5],central_directory_offset=ev[6],archive_comment_hex=raw[end+22:].hex())
def record(blobs):
 name=DIST+'/RECORD'
 if name not in blobs:raise ValueError('RECORD absent')
 text=blobs[name].decode('utf8',errors='strict');seen={}
 for row in csv.reader(bytesio.StringIO(text,newline='')):
  if len(row)!=3 or row[0]in seen or len(seen)>=2048:raise ValueError('RECORD fields/duplicates/cap')
  path,encoded,size=row;safe_name(path)
  if path not in blobs:raise ValueError('RECORD unknown path')
  if path==name:
   if encoded or size:raise ValueError('RECORD self fields')
  else:
   b=blobs[path]
   if len(size)>10 or not re.fullmatch('[0-9]+',size) or int(size)!=len(b) or not encoded.startswith('sha256='):raise ValueError('RECORD size/algorithm')
   digest=encoded[7:]
   if re.fullmatch('[A-Za-z0-9_-]{43}',digest)is None or base64.urlsafe_b64encode(hashlib.sha256(b).digest()).rstrip(b'=').decode('ascii')!=digest:raise ValueError('RECORD hash')
  seen[path]=dict(path=path,declared_hash=encoded,declared_size=size)
 if set(seen)!=set(blobs):raise ValueError('RECORD coverage')
 return [seen[n] for n in sorted(seen)]
def metadata(blobs):
 from email.parser import Parser
 from tools.E844_io import scalar
 keys=['Name','Version','Requires-Python','Requires-Dist','License','License-File','Classifier'];out={}
 for member in ['METADATA','WHEEL']:
  b=blobs.get(DIST+'/'+member)
  if b is None or len(b)>65536:raise ValueError('required metadata absent/cap')
  text=scalar(b.decode('utf8',errors='strict'));msg=Parser().parsestr(text,headersonly=True)
  fields=keys if member=='METADATA' else ['Wheel-Version','Root-Is-Purelib','Tag','Generator']
  out[member]=dict(headers={k:msg.get_all(k,[]) for k in fields},header_presence={k:k in msg for k in fields},parser_normalization_not_byte_verbatim=True,description_body_not_reviewed=True)
 m=out['METADATA']['headers'];w=out['WHEEL']['headers']
 if len(m['Name'])!=1 or re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]*',m['Name'][0])is None or re.sub('[-_.]+','-',m['Name'][0]).lower()!='open-clip-torch' or m['Version']!=['2.24.0'] or w['Wheel-Version']!=['1.0'] or w['Root-Is-Purelib']!=['true'] or w['Tag']!=['py3-none-any']:raise ValueError('embedded identity/tags')
 for block in out.values():
  for values in block['headers'].values():
   if len(values)>128 or any(len(s)>4096 for s in values):raise ValueError('metadata field caps')
 license=blobs.get(DIST+'/LICENSE')
 if license is None:out['LICENSE']=dict(present=False,text=None,unknown='EXACT_LICENSE_PATH_MISSING_NO_ALTERNATE')
 else:
  if len(license)>16384:raise ValueError('license cap')
  out['LICENSE']=dict(present=True,text=scalar(license.decode('utf8',errors='strict')),unknown=None)
 return out
def inspect(raw):
 rows,blobs,layout=archive(raw);records=record(blobs);meta=metadata(blobs);roots={}
 for r in rows:root=r['name'].split('/')[0];roots[root]=roots.get(root,0)+1
 code=[dict(path=n,present=n in blobs,bytes=len(blobs[n]) if n in blobs else None,SHA256=hashlib.sha256(blobs[n]).hexdigest() if n in blobs else None,byte_line_count=len(blobs[n].splitlines()) if n in blobs else None,body_semantically_unreviewed=True) for n in CODE]
 hooks=[r['name'] for r in rows if r['name'].endswith('.pth') or r['name'].endswith('/entry_points.txt') or '.data/scripts/'in r['name']]
 return dict(member_count=len(rows),non_directory_files=len(blobs),uncompressed_total_bytes=sum(len(x) for x in blobs.values()),members=rows,layout=layout,RECORD_entries=records,RECORD_all_files_verified=True,metadata=meta,root_namespace_counts=roots,fixed_code_paths=code,unreviewed_entrypoint_hook_locators=hooks,no_AST_code_review_extraction_install_model_or_native=True)
