import hashlib
from tools import E1037_io as io
from tools.E1007_zip_B import inspect_zip
from tools.E1010_local_B import inspect as local
from tools.E1010_crc_B import crc32
from tools.E1037_native import run
def project(p,out,owned=False):
 io.validate(p,out,owned);descriptor=p['archive'];binary=io.local(descriptor['path']).read_bytes();listing=inspect_zip(binary)
 if binary[:4]!=bytes([80,75,3,4]) or listing['directory_member_count']!=descriptor['directory_count'] or listing['all_derived_members_UTF8_SHA256']!=descriptor['directory_fingerprint']:raise ValueError('directory source mismatch')
 names=[];full=set();pending=[];advertised=0
 for row in listing['members']:
  name=row['name'];base=''
  for c in name:
   if c=='/':base=''
   else:base+=c
  names.append(base)
  if name in full or not name.isascii() or name.startswith('-') or any(c in '*?[]' or ord(c)<32 or ord(c)>126 for c in name):raise ValueError('literal name')
  full.add(name)
  if not row['safe_relative_path'] or row['flags']not in (0,8,2048,2056) or row['directory_by_name']or row['directory_by_attr']or row['reported_symlink']or row['reported_special_file']or row['UnicodePath_extra_present']or not row['compression_supported']or not 0<row['reported_uncompressed_bytes']<=p['member_cap']:raise ValueError('ordinary selected member')
  proof=local(binary,row,listing['central_directory_offset']);pending.append((row,proof));advertised+=row['reported_uncompressed_bytes']
 if sorted(names)!=p['expected_basenames'] or advertised>p['total_cap']:raise ValueError('exact two basenames/total')
 spans=sorted((v['local_header_offset'],v['compressed_end']+v['data_descriptor_bytes'])for _,v in pending)
 for x,y in zip(spans,spans[1:]):
  if x[1]>y[0]:raise ValueError('overlap')
 io.local(out).mkdir(exist_ok=False);records=[];files=[];terminals=[];total=0
 for row,proof in pending:
  i=row['index'];stem=out+'/'+str(i);io.write(stem+'_intent.json',dict(utc=io.now(),source_index=i,all_member_preflights_completed=True,opaque_only=True));t=run([p['native_executable'],'-xOf',str(io.local(descriptor['path'])),'--',row['name']],stem,p['member_cap'],p['native_stderr_cap'],p['native_seconds']);terminals.append(stem+'_terminal.json');file=t['stdout']['path'];raw=io.local(file).read_bytes();n=len(raw);crc=crc32(raw);digest=hashlib.sha256(raw).hexdigest();ok=t['child_ended'] and t['returncode']==0 and not t['timeout']and not t['stdout_overflow']and not t['stderr_overflow']and not t['capture_errors']and total+n<=p['total_cap'];matching=n==row['reported_uncompressed_bytes'] and crc==row['reported_CRC32']
  io.write(stem+'_byte_receipt.json',dict(utc=io.now(),status='COMPLETE'if ok else'INCOMPLETE',retained_bytes=n,retained_SHA256=digest,retained_CRC32=crc,complete_EOF_size_CRC_verified=bool(ok and matching)))
  if not ok:raise ValueError('native bounded decode refusal')
  total+=n;records.append(dict(source_index=i,source_metadata=row,local_proof=proof,measured_bytes=n,measured_CRC32=crc,measured_SHA256=digest,matches_declared_size_CRC=matching,opaque_only=True));files.append(dict(source_index=i,path=file,bytes=n,SHA256=digest))
 io.after(p);return records,files,terminals
