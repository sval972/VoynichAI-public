import zlib,hashlib,json
from tools import E1009_io as io
from tools.E1000_frame_B import decode
def load(desc,profile):
 if type(profile)is not dict or set(profile)!={'record_counts','source_counts'}or type(profile['record_counts'])is not dict or set(profile['record_counts'])!={'classification','pair','group'}or any(type(n)is not int or not 0<=n<=100000 for n in profile['record_counts'].values())or type(profile['source_counts'])is not list or len(profile['source_counts'])!=2 or any(type(n)is not int or not 0<=n<=65534 for n in profile['source_counts']):raise ValueError('expected profile schema')
 if type(desc)!=dict or sorted(desc)!=['path','path_SHA256','receipt','receipt_SHA256']:raise ValueError('descriptor keys')
 hashes=[io.sha(desc[k])for k in ['path','receipt']]
 if hashes!=[desc['path_SHA256'],desc['receipt_SHA256']]:raise ValueError('identity')
 b=io.local(desc['receipt']).read_bytes()
 if len(b)>4096:raise ValueError('receipt size')
 r=decode(b)
 if type(r)!=dict or sorted(r)!=sorted('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())or r['status']!='COMPLETE':raise ValueError('receipt schema')
 for k in ['rows','decoded_bytes','compressed_bytes']:
  if type(r[k])!=int or r[k]<0:raise ValueError('count type')
 if r['rows']>100000 or r['decoded_bytes']>16777216 or r['compressed_bytes']!=io.local(desc['path']).stat().st_size or r['compressed_SHA256']!=hashes[0]:raise ValueError('bounds/receipt')
 records=[];buffer=b'';total=0;digest=hashlib.sha256();dec=zlib.decompressobj(31)
 def consume(chunk):
  nonlocal buffer,total
  total+=len(chunk)
  if total>16777216:raise ValueError('logical size')
  digest.update(chunk);buffer+=chunk
  while b'\n'in buffer:
   line,buffer=buffer.split(b'\n',1);line+=b'\n'
   if len(line)>1048576:raise ValueError('line cap')
   x=decode(line)
   if type(x)!=dict or x.get('record_type')not in ('classification','pair','group'):raise ValueError('record frame')
   if (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')!=line:raise ValueError('canonical source record')
   records.append(x)
   if len(records)>100000:raise ValueError('row bound')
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
 if not dec.eof or buffer or len(records)!=sum(profile['record_counts'].values())or len(records)!=r['rows']or total!=r['decoded_bytes']or digest.hexdigest()!=r['decoded_SHA256']:raise ValueError('EOF/receipt/source rows')
 if [io.sha(desc[k])for k in ['path','receipt']]!=hashes:raise ValueError('input changed')
 return records
