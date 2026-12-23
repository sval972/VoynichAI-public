import gzip,hashlib,json
from tools import E1009_io as io
from tools.E1000_frame_A import parse
from tools.E991_ledger_io import canonical
def load(desc,profile):
 if type(profile)is not dict or set(profile)!={'record_counts','source_counts'}or type(profile['record_counts'])is not dict or set(profile['record_counts'])!={'classification','pair','group'}or any(type(n)is not int or not 0<=n<=100000 for n in profile['record_counts'].values())or type(profile['source_counts'])is not list or len(profile['source_counts'])!=2 or any(type(n)is not int or not 0<=n<=65534 for n in profile['source_counts']):raise ValueError('expected profile schema')
 if type(desc)is not dict or set(desc)!={'path','receipt','path_SHA256','receipt_SHA256'}:raise ValueError('descriptor')
 if io.sha(desc['path'])!=desc['path_SHA256']or io.sha(desc['receipt'])!=desc['receipt_SHA256']:raise ValueError('input identity')
 raw_receipt=io.local(desc['receipt']).read_bytes()
 if len(raw_receipt)>4096:raise ValueError('receipt cap')
 r=parse(raw_receipt)
 if set(r)!=set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())or r['status']!='COMPLETE':raise ValueError('complete receipt')
 for k in ['rows','decoded_bytes','compressed_bytes']:
  if type(r[k])is not int or r[k]<0:raise ValueError('receipt count')
 if r['rows']>100000 or r['decoded_bytes']>16*2**20 or io.local(desc['path']).stat().st_size!=r['compressed_bytes']or desc['path_SHA256']!=r['compressed_SHA256']:raise ValueError('receipt bounds')
 rows=[];digest=hashlib.sha256();size=0
 with gzip.open(io.local(desc['path']),'rb')as f:
  while True:
   line=f.readline(2**20+1)
   if not line:break
   size+=len(line)
   if len(line)>2**20 or not line.endswith(b'\n')or size>16*2**20:raise ValueError('row/logical cap')
   digest.update(line);x=parse(line)
   if type(x)is not dict or x.get('record_type')not in ['classification','pair','group']or canonical(x)!=line:raise ValueError('canonical typed source row')
   rows.append(x)
   if len(rows)>100000:raise ValueError('row count cap')
 if len(rows)!=sum(profile['record_counts'].values())or len(rows)!=r['rows']or size!=r['decoded_bytes']or digest.hexdigest()!=r['decoded_SHA256']:raise ValueError('complete receipt/expected source rows')
 if io.sha(desc['path'])!=desc['path_SHA256']or io.sha(desc['receipt'])!=desc['receipt_SHA256']:raise ValueError('input changed')
 return rows
