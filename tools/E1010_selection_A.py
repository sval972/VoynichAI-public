import gzip,hashlib,re
from tools import E1010_io as io
from tools.E1000_frame_A import parse
from tools.E991_ledger_io import canonical
def load(d,expected_hash):
 if type(d)is not dict or set(d)!={'path','receipt','path_SHA256','receipt_SHA256'}:raise ValueError('selection descriptor')
 if io.sha(d['path'])!=d['path_SHA256']or io.sha(d['receipt'])!=d['receipt_SHA256']:raise ValueError('selection identity')
 rb=io.local(d['receipt']).read_bytes()
 if len(rb)>4096:raise ValueError('receipt cap')
 r=parse(rb)
 if type(r)is not dict or set(r)!=set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())or r['status']!='COMPLETE'or type(r['rows'])is not int or r['rows']!=8 or type(r['decoded_bytes'])is not int or not 0<=r['decoded_bytes']<=16384 or type(r['compressed_bytes'])is not int or r['compressed_bytes']!=io.local(d['path']).stat().st_size or r['compressed_SHA256']!=d['path_SHA256']or r['decoded_SHA256']!=expected_hash:raise ValueError('selection receipt')
 rows=[];decoded=b''
 with gzip.open(io.local(d['path']),'rb')as f:
  while True:
   line=f.readline(16385)
   if not line:break
   decoded+=line
   if len(decoded)>16384 or not line.endswith(b'\n'):raise ValueError('selection cap')
   x=parse(line)
   if type(x)is not dict or set(x)!={'ordinal','key','pair_record_index','image_index','stroke_index','role','payload_read_permission','no_writer_identity_inferred'}or canonical(x)!=line or type(x['ordinal'])is not int or x['ordinal']!=len(rows):raise ValueError('selection row')
   if x['role']!='EXTERNAL_CONTROL_DEVELOPMENT_PILOT'or x['payload_read_permission']!='CLOSED'or x['no_writer_identity_inferred']is not True:raise ValueError('closed default/roles')
   k=x['key']
   if type(k)is not list or len(k)!=3 or k[0]!='Latin'or any(type(v)is not str or not 1<=len(v)<=1024 or v in ['.','..']or any(c in '/\\:'or ord(c)<32 or ord(c)==127 for c in v)for v in k):raise ValueError('literal selected key')
   if any(type(x[n])is not int or not 0<=x[n]<=65534 for n in ['pair_record_index','image_index','stroke_index']):raise ValueError('selected original indices')
   if rows and tuple(v.encode('utf8')for v in k)<=tuple(v.encode('utf8')for v in rows[-1]['key']):raise ValueError('selection key order')
   rows.append(x)
 if len(rows)!=8 or len(decoded)!=r['decoded_bytes']or hashlib.sha256(decoded).hexdigest()!=expected_hash:raise ValueError('full selection receipt')
 for n in ['pair_record_index','image_index','stroke_index']:
  if len({x[n]for x in rows})!=8:raise ValueError('selection reused index')
 groups={}
 for x in rows:groups[x['key'][1]]=groups.get(x['key'][1],0)+1
 if len(groups)!=4 or set(groups.values())!={2}:raise ValueError('four by two selection')
 if io.sha(d['path'])!=d['path_SHA256']or io.sha(d['receipt'])!=d['receipt_SHA256']:raise ValueError('selection changed')
 return rows
