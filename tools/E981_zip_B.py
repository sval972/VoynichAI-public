"""Separate binary EOCD/central-record walker; no zipfile import or decompressor."""
import struct,hashlib,json,binascii

def inspect_zip(raw,ids):
 if type(raw)!=bytes or len(raw)<22 or len(raw)>1048576:raise ValueError('bounds')
 if type(ids)!=list or len(ids)>256:raise ValueError('IDs')
 for value in ids:
  if type(value)!=str or len(value)<1 or len(value)>256 or any(c=='\0'or 55296<=ord(c)<=57343 for c in value):raise ValueError('ID scalar')
 found=[]
 for pos in range(len(raw)-22,max(-1,len(raw)-65558),-1):
  if raw[pos:pos+4]==b'PK\x05\x06':
   values=struct.unpack_from('<4sHHHHIIH',raw,pos)
   if pos+22+values[7]==len(raw):found.append((pos,values))
 if len(found)!=1:raise ValueError('EOCD candidates')
 end,e=found[0];disk,firstdisk,here,count,cdsize,cdoffset,clen=e[1:]
 if disk or firstdisk or here!=count or count>256 or count==65535 or cdsize==4294967295 or cdoffset==4294967295 or cdoffset+cdsize!=end:raise ValueError('EOCD contract')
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
  supported=method==0 or method==8;unicode_extra=28789 in types;candidate=bool(safe and not dir_name and not dir_attr and not symlink and not special and supported and not unicode_extra and name.split('/')[-1].endswith('.txt'))
  rows.append(dict(index=len(rows),name=name,name_encoding=encoding,original_name_bytes=len(namebytes),original_name_SHA256=hashlib.sha256(namebytes).hexdigest(),flags=flags,compression_method=method,compression_supported=supported,reported_CRC32=crc,reported_compressed_bytes=compressed,reported_uncompressed_bytes=uncompressed,reported_local_header_offset=local,create_version=create_version,create_system=system,extract_version=extract_version,reserved=reserved,start_disk=memberdisk,internal_attr=iattr,external_attr=eattr,DOS_derived_date_time=[(date>>9)+1980,(date>>5)&15,date&31,time>>11,(time>>5)&63,(time&31)*2],directory_by_name=dir_name,directory_by_attr=dir_attr,UNIX_file_type_bits=unixmode,reported_symlink=symlink,reported_special_file=special,safe_relative_path=safe,UnicodePath_extra_present=unicode_extra,extra_types=types,extra_bytes=len(extra),extra_SHA256=hashlib.sha256(extra).hexdigest(),member_comment_bytes=len(comment),member_comment_SHA256=hashlib.sha256(comment).hexdigest(),eligible_literal_text_candidate=candidate))
 if cursor!=end or len(rows)!=count or rows and min(r['reported_local_header_offset']for r in rows)!=0 or not rows and cdoffset!=0:raise ValueError('directory exhaustion/count/prefix')
 mapping=[];duplicates=[]
 for i,value in enumerate(ids):
  if ids.count(value)>1 and value not in duplicates:duplicates.append(value)
  matches=[]
  for row in rows:
   if row['eligible_literal_text_candidate']:
    base=row['name'].split('/')[-1]
    if base[:-4]==value:matches.append(row['index'])
  mapping.append(dict(metadata_row_index=i,literal_id=value,matched_member_indices=matches))
 duplicate_names=[];seen=[]
 for row in rows:
  if row['name']in seen:continue
  seen.append(row['name']);indices=[x['index']for x in rows if x['name']==row['name']]
  if len(indices)>1:duplicate_names.append(dict(name=row['name'],member_indices=indices))
 matched=[]
 for r in mapping:matched.extend(r['matched_member_indices'])
 total=0
 for r in rows:total+=r['reported_uncompressed_bytes']
 prediction=len(ids)>0 and len(duplicates)==0 and all(len(r['matched_member_indices'])==1 for r in mapping)and total<=2097152
 archivecomment=raw[end+22:]
 return dict(directory_member_count=len(rows),central_directory_bytes=cdsize,central_directory_offset=cdoffset,EOCD_offset=end,archive_comment_bytes=clen,archive_comment_SHA256=hashlib.sha256(archivecomment).hexdigest(),members=rows,all_derived_members_UTF8_SHA256=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),metadata_ID_count=len(ids),metadata_IDs=ids,duplicate_metadata_ID_values=duplicates,duplicate_member_name_groups=duplicate_names,metadata_mapping=mapping,unmatched_member_indices=[r['index']for r in rows if r['index']not in matched],unmatched_eligible_text_member_indices=[r['index']for r in rows if r['eligible_literal_text_candidate']and r['index']not in matched],advertised_total_uncompressed_bytes=total,advertised_size_within_cap=total<=2097152,reported_member_CRCs_not_verified=True,member_payload_decompressions=0,no_semantic_or_producer_identity_inferred=True,prediction_pass=prediction,P1='COMPLETE_LITERAL_ID_DIRECTORY_CORRESPONDENCE_ONLY'if prediction else'LITERAL_ID_DIRECTORY_CORRESPONDENCE_NOT_ESTABLISHED')
