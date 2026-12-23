import zlib,hashlib,json,string
from tools import E1008_io as io
from tools.E1000_frame_B import decode
def member(v):
 ints='index original_name_bytes flags compression_method reported_CRC32 reported_compressed_bytes reported_uncompressed_bytes reported_local_header_offset create_version create_system extract_version reserved start_disk internal_attr external_attr extra_bytes member_comment_bytes'.split();bs='compression_supported directory_by_name directory_by_attr reported_symlink reported_special_file safe_relative_path UnicodePath_extra_present'.split();ss='name name_encoding original_name_hex original_name_SHA256 extra_SHA256 member_comment_SHA256'.split()
 if type(v)!=dict or sorted(v)!=sorted(ints+bs+ss+['DOS_derived_date_time','UNIX_file_type_bits','extra_types']):raise ValueError('keys')
 for k in ints:
  if type(v[k])!=int or v[k]<0 or v[k]>4294967295:raise ValueError('integer metadata')
 for k in bs:
  if type(v[k])!=bool:raise ValueError('boolean metadata')
 for k in ss:
  if type(v[k])!=str:raise ValueError('string metadata')
 name=v['name'];encoding='utf-8'if v['flags']&2048 else'cp437'
 if not 1<=len(name)<=1024 or any(c=='\0'for c in name)or v['name_encoding']!=encoding:raise ValueError('name/encoding')
 hx=v['original_name_hex']
 if len(hx)!=2*v['original_name_bytes']or any(c not in '0123456789abcdef'for c in hx):raise ValueError('hex encoding')
 raw=bytes.fromhex(hx)
 if raw.decode(encoding)!=name or hashlib.sha256(raw).hexdigest()!=v['original_name_SHA256']:raise ValueError('name identity')
 for k in ['original_name_SHA256','extra_SHA256','member_comment_SHA256']:
  if len(v[k])!=64 or any(c not in '0123456789abcdef'for c in v[k]):raise ValueError('hash metadata')
 if type(v['extra_types'])!=list or any(type(n)!=int or n not in range(65536)for n in v['extra_types']):raise ValueError('extra metadata')
 if type(v['DOS_derived_date_time'])!=list or len(v['DOS_derived_date_time'])!=6 or any(type(n)!=int or n<0 for n in v['DOS_derived_date_time']):raise ValueError('date fields')
 mode=(v['external_attr']//65536)&61440 if v['create_system']==3 else None
 if v['UNIX_file_type_bits']!=mode or mode is not None and type(v['UNIX_file_type_bits'])!=int:raise ValueError('mode')
 isdir=name[-1:]=='/';safe=True
 if name[0:1]=='/'or '\\'in name or ':'in name:safe=False
 if any(ord(c)<32 or ord(c)==127 for c in name):safe=False
 for part in (name[:-1]if isdir else name).split('/'):
  if part in ('','.','..'):safe=False
 facts=[('directory_by_name',isdir),('directory_by_attr',bool(v['external_attr']&16)or mode==16384),('reported_symlink',mode==40960),('reported_special_file',mode not in (None,0,32768,16384,40960)),('safe_relative_path',safe),('compression_supported',v['compression_method']==0 or v['compression_method']==8),('UnicodePath_extra_present',28789 in v['extra_types'])]
 if any(v[k]!=b for k,b in facts):raise ValueError('derived facts')
 return v
def load(desc,expected_counts):
 if type(expected_counts)!=list or len(expected_counts)!=2 or any(type(n)!=int or n<0 or n>65534 for n in expected_counts):raise ValueError('expected count schema')
 if type(desc)!=dict or sorted(desc)!=['path','path_SHA256','receipt','receipt_SHA256']:raise ValueError('descriptor keys')
 hashes=[io.sha(desc[k])for k in ['path','receipt']]
 if hashes!=[desc['path_SHA256'],desc['receipt_SHA256']]:raise ValueError('identity')
 b=io.local(desc['receipt']).read_bytes()
 if len(b)>4096:raise ValueError('receipt size')
 r=decode(b)
 if type(r)!=dict or sorted(r)!=sorted('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())or r['status']!='COMPLETE':raise ValueError('receipt schema')
 for k in ['rows','decoded_bytes','compressed_bytes']:
  if type(r[k])!=int or r[k]<0:raise ValueError('count type')
 if r['rows']>131068 or r['decoded_bytes']>134217728 or r['compressed_bytes']!=io.local(desc['path']).stat().st_size or r['compressed_SHA256']!=hashes[0]:raise ValueError('bounds/receipt')
 records=[];counts=[0,0];last=0;buffer=b'';total=0;digest=hashlib.sha256();dec=zlib.decompressobj(31)
 def consume(chunk):
  nonlocal buffer,total,last
  total+=len(chunk)
  if total>134217728:raise ValueError('logical size')
  digest.update(chunk);buffer+=chunk
  while b'\n'in buffer:
   line,buffer=buffer.split(b'\n',1);line+=b'\n'
   if len(line)>1048576:raise ValueError('line cap')
   x=decode(line)
   if type(x)!=dict or sorted(x)!=['member','slot']or type(x['slot'])!=int or x['slot']not in (0,1)or x['slot']<last:raise ValueError('slot/order')
   n=x['slot'];last=n;v=member(x['member'])
   if v['index']!=counts[n]:raise ValueError('source index')
   if (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')!=line:raise ValueError('canonical source row')
   counts[n]+=1;records.append(x)
   if len(records)>131068:raise ValueError('row bound')
  if len(buffer)>1048576:raise ValueError('unfinished row cap')
 with io.local(desc['path']).open('rb')as f:
  while True:
   chunk=f.read(65536)
   if not chunk:break
   pending=chunk
   while pending:
    consume(dec.decompress(pending,1048576));pending=dec.unconsumed_tail
    if dec.unused_data:raise ValueError('trailing compressed data')
 consume(dec.flush())
 if not dec.eof or buffer or counts!=expected_counts or len(records)!=r['rows']or total!=r['decoded_bytes']or digest.hexdigest()!=r['decoded_SHA256']:raise ValueError('EOF/receipt/source rows')
 if [io.sha(desc[k])for k in ['path','receipt']]!=hashes:raise ValueError('input changed')
 return records
