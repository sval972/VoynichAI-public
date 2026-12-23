"""Separate binary EOCD/central-record walker; no zipfile import or decompressor."""
import struct,hashlib,json,binascii

def inspect_zip(raw):
 if type(raw)!=bytes or len(raw)<22 or len(raw)>41943040:raise ValueError('bounds')
 found=[]
 for pos in range(len(raw)-22,max(-1,len(raw)-65558),-1):
  if raw[pos:pos+4]==b'PK\x05\x06':
   values=struct.unpack_from('<4sHHHHIIH',raw,pos)
   if pos+22+values[7]==len(raw):found.append((pos,values))
 if len(found)!=1:raise ValueError('EOCD candidates')
 end,e=found[0];disk,firstdisk,here,count,cdsize,cdoffset,clen=e[1:]
 if disk or firstdisk or here!=count or count>65534 or count==65535 or cdsize==4294967295 or cdoffset==4294967295 or cdoffset+cdsize!=end:raise ValueError('EOCD contract')
 if cdsize>16777216:raise ValueError('central directory cap')
 rows=[];cursor=cdoffset
 while cursor<end:
  if cursor+46>end:raise ValueError('central fixed length')
  v=struct.unpack_from('<4s6H3I5H2I',raw,cursor)
  if v[0]!=b'PK\x01\x02':raise ValueError('central signature')
  made,needed,flags,method,time,date,crc,compressed,uncompressed,nlen,elen,comlen,memberdisk,iattr,eattr,local=v[1:]
  cursor+=46;stop=cursor+nlen+elen+comlen
  if stop>end:raise ValueError('central variable length')
  namebytes=raw[cursor:cursor+nlen];extra=raw[cursor+nlen:cursor+nlen+elen];comment=raw[cursor+nlen+elen:stop];cursor=stop
  encoding='utf-8'if flags&2048 else'cp437';name=namebytes.decode(encoding)
  if len(name)<1 or len(name)>1024 or any(c=='\0'or 55296<=ord(c)<=57343 for c in name):raise ValueError('name')
  create_version=made&255;system=made>>8;extract_version=needed&255;reserved=needed>>8
  if memberdisk!=0 or extract_version>63 or flags&65 or compressed==4294967295 or uncompressed==4294967295 or local==4294967295 or local>=cdoffset:raise ValueError('member contract')
  types=[];j=0
  while j<len(extra):
   if j+4>len(extra):raise ValueError('extra prefix')
   kind,n=struct.unpack_from('<HH',extra,j);j+=4
   if j+n>len(extra)or kind==1:raise ValueError('extra contract')
   data=extra[j:j+n];types.append(kind);j+=n
   if kind==0x7075:
    if len(data)<5:raise ValueError('UnicodePath prefix')
    version,expectedcrc=struct.unpack_from('<BI',data)
    if version==1 and expectedcrc==binascii.crc32(namebytes):data[5:].decode('utf8')
  dir_name=name[-1:]=='/';unixmode=((eattr>>16)&61440)if system==3 else None
  dir_attr=bool(eattr&16)or unixmode==16384;symlink=unixmode==40960;special=unixmode not in (None,0,32768,16384,40960)
  safe=True
  if name[0:1]=='/'or '\\'in name or ':'in name:safe=False
  for char in name:
   if ord(char)<32 or ord(char)==127:safe=False
  pieces=(name[:-1]if dir_name else name).split('/')
  if any(p==''or p=='.'or p=='..'for p in pieces):safe=False
  supported=method==0 or method==8;unicode_extra=28789 in types
  rows.append(dict(index=len(rows),name=name,name_encoding=encoding,original_name_bytes=len(namebytes),original_name_hex=namebytes.hex(),original_name_SHA256=hashlib.sha256(namebytes).hexdigest(),flags=flags,compression_method=method,compression_supported=supported,reported_CRC32=crc,reported_compressed_bytes=compressed,reported_uncompressed_bytes=uncompressed,reported_local_header_offset=local,create_version=create_version,create_system=system,extract_version=extract_version,reserved=reserved,start_disk=memberdisk,internal_attr=iattr,external_attr=eattr,DOS_derived_date_time=[(date>>9)+1980,(date>>5)&15,date&31,time>>11,(time>>5)&63,(time&31)*2],directory_by_name=dir_name,directory_by_attr=dir_attr,UNIX_file_type_bits=unixmode,reported_symlink=symlink,reported_special_file=special,safe_relative_path=safe,UnicodePath_extra_present=unicode_extra,extra_types=types,extra_bytes=len(extra),extra_SHA256=hashlib.sha256(extra).hexdigest(),member_comment_bytes=len(comment),member_comment_SHA256=hashlib.sha256(comment).hexdigest()))
 if cursor!=end or len(rows)!=count or rows and min(r['reported_local_header_offset']for r in rows)!=0 or not rows and cdoffset!=0:raise ValueError('directory exhaustion/count/prefix')
 names=sorted(r['name']for r in rows);duplicates=0;j=0
 while j<len(names):
  k=j+1
  while k<len(names)and names[k]==names[j]:k+=1
  if k-j>1:duplicates+=1
  j=k
 size_cd=cdsize;offset_cd=cdoffset;comment=raw[end+22:]
 total=sum(r['reported_uncompressed_bytes']for r in rows)
 if total>512*2**20:raise ValueError('reported total cap; no decompression')
 return dict(directory_member_count=len(rows),central_directory_bytes=size_cd,central_directory_offset=offset_cd,EOCD_offset=end,archive_comment_bytes=len(comment),archive_comment_SHA256=hashlib.sha256(comment).hexdigest(),members=rows,all_derived_members_UTF8_SHA256=hashlib.sha256(__import__('json').dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),duplicate_member_name_groups_count=duplicates,advertised_total_uncompressed_bytes=total,reported_member_CRCs_not_verified=True,member_payload_decompressions=0,no_semantic_or_producer_identity_inferred=True)
