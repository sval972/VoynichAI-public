import zlib,hashlib,json
from tools import E1010_io as io
from tools.E1000_frame_B import decode
def load(d,expected_hash):
 if type(d)!=dict or sorted(d)!=['path','path_SHA256','receipt','receipt_SHA256']:raise ValueError('descriptor')
 old=[io.sha(d[n])for n in ['path','receipt']]
 if old!=[d['path_SHA256'],d['receipt_SHA256']]:raise ValueError('identity')
 b=io.local(d['receipt']).read_bytes()
 if len(b)>4096:raise ValueError('receipt size')
 r=decode(b)
 if type(r)!=dict or sorted(r)!=sorted('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split())or r['status']!='COMPLETE'or type(r['rows'])!=int or r['rows']!=8 or type(r['decoded_bytes'])!=int or r['decoded_bytes']<0 or r['decoded_bytes']>16384 or type(r['compressed_bytes'])!=int or r['compressed_bytes']!=io.local(d['path']).stat().st_size or r['compressed_SHA256']!=old[0]or r['decoded_SHA256']!=expected_hash:raise ValueError('receipt frame')
 raw=io.local(d['path']).read_bytes()
 if len(raw)>32768:raise ValueError('compressed selection bound')
 dec=zlib.decompressobj(31);plain=dec.decompress(raw,16385)
 if len(plain)>16384 or dec.unconsumed_tail or dec.unused_data:raise ValueError('bounded gzip frame')
 plain+=dec.flush()
 if not dec.eof or len(plain)>16384 or len(plain)!=r['decoded_bytes']or hashlib.sha256(plain).hexdigest()!=expected_hash or not plain.endswith(b'\n'):raise ValueError('selection CRC/EOF/identity')
 lines=plain.splitlines(keepends=True);rows=[];previous=None;indices=[set(),set(),set()];groups=[]
 for line in lines:
  x=decode(line)
  if type(x)!=dict or sorted(x)!=sorted(['ordinal','key','pair_record_index','image_index','stroke_index','role','payload_read_permission','no_writer_identity_inferred'])or (json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode('ascii')!=line:raise ValueError('canonical selection row')
  if type(x['ordinal'])!=int or x['ordinal']!=len(rows)or x['role']!='EXTERNAL_CONTROL_DEVELOPMENT_PILOT'or x['payload_read_permission']!='CLOSED'or x['no_writer_identity_inferred']is not True:raise ValueError('selection ordinal/role')
  k=x['key']
  if type(k)!=list or len(k)!=3 or k[0]!='Latin':raise ValueError('selected alphabet')
  for text in k:
   if type(text)!=str or len(text)<1 or len(text)>1024 or text in ('.','..')or any(c in ('/','\\',':')or ord(c)<32 or ord(c)==127 for c in text):raise ValueError('component')
  encoded=tuple(text.encode('utf8')for text in k)
  if previous is not None and encoded<=previous:raise ValueError('selected key order')
  previous=encoded
  for j,n in enumerate(['pair_record_index','image_index','stroke_index']):
   v=x[n]
   if type(v)!=int or v<0 or v>65534 or v in indices[j]:raise ValueError('index identity')
   indices[j].add(v)
  groups.append(k[1]);rows.append(x)
 if len(rows)!=8 or len(set(groups))!=4 or any(groups.count(g)!=2 for g in groups):raise ValueError('exact eight/four by two')
 if [io.sha(d[n])for n in ['path','receipt']]!=old:raise ValueError('selection changed')
 return rows
