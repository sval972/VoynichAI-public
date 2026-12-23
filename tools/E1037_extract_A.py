import io as buffer,zipfile,hashlib,binascii
from collections import Counter
from tools import E1037_io as io
from tools.E1007_zip_A import inspect_zip
from tools.E1010_local_A import inspect as local
def project(p,out,owned=False):
 io.validate(p,out,owned);d=p['archive'];raw=io.local(d['path']).read_bytes();m=inspect_zip(raw)
 if not raw.startswith(b'PK\x03\x04') or m['directory_member_count']!=2 or m['all_derived_members_UTF8_SHA256']!=d['directory_fingerprint']:raise ValueError('full source directory identity')
 rows=m['members'];assert Counter(r['name'].rsplit('/',1)[-1]for r in rows)==Counter(p['expected_basenames']) and len({r['name']for r in rows})==2
 pending=[]
 for row in rows:
  name=row['name'];assert row['safe_relative_path'] and name.isascii() and not any(c in '*?[]' or ord(c)<32 or ord(c)==127 for c in name) and not name.startswith('-')
  assert row['flags']in [0,8,2048,2056] and not any(row[k]for k in ['directory_by_name','directory_by_attr','reported_symlink','reported_special_file','UnicodePath_extra_present']) and row['compression_supported'] and 0<row['reported_uncompressed_bytes']<=p['member_cap']
  proof=local(raw,row,m['central_directory_offset']);pending.append((row,proof))
 intervals=sorted((v['local_header_offset'],v['compressed_end']+v['data_descriptor_bytes'])for _,v in pending);assert all(intervals[i][1]<=intervals[i+1][0]for i in range(len(intervals)-1))
 assert sum(r['reported_uncompressed_bytes']for r,_ in pending)<=p['total_cap'];io.local(out).mkdir(exist_ok=False);records=[];files=[];total=0
 with zipfile.ZipFile(buffer.BytesIO(raw))as z:
  infos=z.infolist()
  for row,proof in pending:
   i=row['index'];stem=out+'/'+str(i);path=stem+'.bin';io.write(stem+'_intent.json',dict(utc=io.now(),source_index=i,all_member_preflights_completed=True,opaque_only=True));n=crc=0;digest=hashlib.sha256();complete=False;matching=None
   try:
    with z.open(infos[i],'r')as src,io.local(path).open('xb')as dst:
     while True:
      chunk=src.read(min(65536,p['member_cap']-n+1))
      if not chunk:break
      dst.write(chunk);n+=len(chunk);crc=binascii.crc32(chunk,crc);digest.update(chunk)
      if n>p['member_cap'] or total+n>p['total_cap']:raise ValueError('measured byte cap')
    complete=True;matching=n==row['reported_uncompressed_bytes'] and crc==row['reported_CRC32']
   finally:io.write(stem+'_byte_receipt.json',dict(utc=io.now(),status='COMPLETE'if complete else'INCOMPLETE',retained_bytes=n,retained_SHA256=digest.hexdigest(),retained_CRC32=crc,complete_EOF_size_CRC_verified=bool(complete and matching)))
   total+=n;records.append(dict(source_index=i,source_metadata=row,local_proof=proof,measured_bytes=n,measured_CRC32=crc,measured_SHA256=digest.hexdigest(),matches_declared_size_CRC=matching,opaque_only=True));files.append(dict(source_index=i,path=path,bytes=n,SHA256=digest.hexdigest()))
 io.after(p);return records,files,[]
