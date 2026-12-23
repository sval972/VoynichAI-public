"""Standard ZIP directory reader, original names only; no member opens."""
import io,zipfile,struct,re,hashlib,collections,stat

def inspect_zip(raw,ids):
 if type(raw)is not bytes or len(raw)>2**20 or len(raw)<22:raise ValueError('archive bounds')
 if type(ids)is not list or len(ids)>256 or any(type(x)is not str or not 1<=len(x)<=256 or '\0'in x or any(0xd800<=ord(c)<=0xdfff for c in x)for x in ids):raise ValueError('metadata IDs')
 candidates=[]
 for m in re.finditer(re.escape(b'PK\x05\x06'),raw[max(0,len(raw)-65557):]):
  pos=max(0,len(raw)-65557)+m.start()
  if pos+22<=len(raw):
   v=struct.unpack_from('<4s4H2IH',raw,pos)
   if pos+22+v[7]==len(raw):candidates.append((pos,v))
 if len(candidates)!=1:raise ValueError('unique EOCD')
 end,e=candidates[0];_,disk,startdisk,on_disk,count,size,offset,commentlen=e
 if disk!=0 or startdisk!=0 or on_disk!=count or count>256 or count==65535 or size==4294967295 or offset==4294967295 or offset+size!=end:raise ValueError('single bounded directory')
 comment=raw[end+22:]
 rows=[];consumed=0
 try:
  with zipfile.ZipFile(io.BytesIO(raw),'r')as archive:
   if archive.start_dir!=offset or archive.comment!=comment:raise ValueError('directory offset/comment')
   members=archive.infolist()
   if len(members)!=count:raise ValueError('directory count')
   for i,v in enumerate(members):
    name=v.orig_filename;encoding='utf-8'if v.flag_bits&2048 else'cp437';namebytes=name.encode(encoding)
    if not 1<=len(name)<=1024 or '\0'in name or any(0xd800<=ord(c)<=0xdfff for c in name):raise ValueError('original name')
    if v.volume!=0 or v.extract_version>63 or v.flag_bits&65 or max(v.file_size,v.compress_size,v.header_offset)>=4294967295 or not 0<=v.header_offset<offset:raise ValueError('unsupported member contract')
    types=[];j=0
    while j<len(v.extra):
     if len(v.extra)-j<4:raise ValueError('extra suffix')
     kind,n=struct.unpack_from('<HH',v.extra,j);j+=4
     if j+n>len(v.extra)or kind==1:raise ValueError('extra structure/ZIP64')
     types.append(kind);j+=n
    unixmode=(v.external_attr>>16)&0o170000 if v.create_system==3 else None
    dir_name=name.endswith('/');dir_attr=bool(v.external_attr&16)or unixmode==stat.S_IFDIR
    symlink=unixmode==stat.S_IFLNK;special=unixmode not in [None,0,stat.S_IFREG,stat.S_IFDIR,stat.S_IFLNK]
    safe=not name.startswith('/')and '\\'not in name and ':'not in name and not any(ord(c)<32 or ord(c)==127 for c in name)and all(p not in ['','.','..']for p in(name[:-1]if dir_name else name).split('/'))
    supported=v.compress_type in [0,8];unicode_extra=0x7075 in types
    eligible=bool(safe and not dir_name and not dir_attr and not symlink and not special and supported and not unicode_extra and name.rsplit('/',1)[-1].endswith('.txt'))
    rows.append(dict(index=i,name=name,name_encoding=encoding,original_name_bytes=len(namebytes),original_name_SHA256=hashlib.sha256(namebytes).hexdigest(),flags=v.flag_bits,compression_method=v.compress_type,compression_supported=supported,reported_CRC32=v.CRC,reported_compressed_bytes=v.compress_size,reported_uncompressed_bytes=v.file_size,reported_local_header_offset=v.header_offset,create_version=v.create_version,create_system=v.create_system,extract_version=v.extract_version,reserved=v.reserved,start_disk=v.volume,internal_attr=v.internal_attr,external_attr=v.external_attr,DOS_derived_date_time=list(v.date_time),directory_by_name=dir_name,directory_by_attr=dir_attr,UNIX_file_type_bits=unixmode,reported_symlink=symlink,reported_special_file=special,safe_relative_path=safe,UnicodePath_extra_present=unicode_extra,extra_types=types,extra_bytes=len(v.extra),extra_SHA256=hashlib.sha256(v.extra).hexdigest(),member_comment_bytes=len(v.comment),member_comment_SHA256=hashlib.sha256(v.comment).hexdigest(),eligible_literal_text_candidate=eligible))
    consumed+=46+len(namebytes)+len(v.extra)+len(v.comment)
 except(zipfile.BadZipFile,NotImplementedError,struct.error,UnicodeError,OverflowError)as ex:raise ValueError('ZIP directory contract')from ex
 if consumed!=size or rows and min(r['reported_local_header_offset']for r in rows)!=0 or not rows and offset!=0:raise ValueError('central exhaustion/prefix')
 by_id={}
 for row in rows:
  if row['eligible_literal_text_candidate']:by_id.setdefault(row['name'].rsplit('/',1)[-1][:-4],[]).append(row['index'])
 mapping=[dict(metadata_row_index=i,literal_id=x,matched_member_indices=by_id.get(x,[]))for i,x in enumerate(ids)];idcounts=collections.Counter(ids);duplicates=list(dict.fromkeys(x for x in ids if idcounts[x]>1));matched={j for r in mapping for j in r['matched_member_indices']}
 names=collections.defaultdict(list)
 for r in rows:names[r['name']].append(r['index'])
 duplicate_names=[dict(name=k,member_indices=v)for k,v in names.items()if len(v)>1]
 total=sum(r['reported_uncompressed_bytes']for r in rows);prediction=bool(ids)and not duplicates and all(len(r['matched_member_indices'])==1 for r in mapping)and total<=2**21
 return dict(directory_member_count=len(rows),central_directory_bytes=size,central_directory_offset=offset,EOCD_offset=end,archive_comment_bytes=commentlen,archive_comment_SHA256=hashlib.sha256(comment).hexdigest(),members=rows,all_derived_members_UTF8_SHA256=hashlib.sha256(__import__('json').dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest(),metadata_ID_count=len(ids),metadata_IDs=ids,duplicate_metadata_ID_values=duplicates,duplicate_member_name_groups=duplicate_names,metadata_mapping=mapping,unmatched_member_indices=[r['index']for r in rows if r['index']not in matched],unmatched_eligible_text_member_indices=[r['index']for r in rows if r['eligible_literal_text_candidate']and r['index']not in matched],advertised_total_uncompressed_bytes=total,advertised_size_within_cap=total<=2**21,reported_member_CRCs_not_verified=True,member_payload_decompressions=0,no_semantic_or_producer_identity_inferred=True,prediction_pass=prediction,P1='COMPLETE_LITERAL_ID_DIRECTORY_CORRESPONDENCE_ONLY'if prediction else'LITERAL_ID_DIRECTORY_CORRESPONDENCE_NOT_ESTABLISHED')
