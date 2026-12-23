import zlib,hashlib,json
from tools import E1016_io as io
from tools.E1000_frame_B import decode
from tools.E1010_selection_B import load as old_load
def load(d,expected_hash,n,g,pilot,pilot_hash):
 if type(n)!=int or type(g)!=int or n!=2*g or g<1 or g>26 or io.local(d['path']).stat().st_size>262144:raise ValueError('selection count/compressed bound')
 if sorted(d)!=sorted(['path','receipt','path_SHA256','receipt_SHA256']):raise ValueError('descriptor')
 before=[io.sha(d[k]) for k in ['path','receipt']]
 if before!=[d['path_SHA256'],d['receipt_SHA256']] or io.local(d['receipt']).stat().st_size>4096:raise ValueError('selection identity')
 r=decode(io.local(d['receipt']).read_bytes());body=io.local(d['path']).read_bytes()
 if set(r)!=set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split()) or r['status']!='COMPLETE' or type(r['rows'])!=int or r['rows']!=n or type(r['decoded_bytes'])!=int or r['decoded_bytes']<0 or r['decoded_bytes']>131072 or type(r['compressed_bytes'])!=int or r['compressed_bytes']!=len(body) or r['compressed_SHA256']!=before[0] or r['decoded_SHA256']!=expected_hash:raise ValueError('receipt')
 engine=zlib.decompressobj(31);raw=engine.decompress(body,131073)
 if not engine.eof or engine.unused_data or engine.unconsumed_tail or len(raw)>131072 or len(raw)!=r['decoded_bytes'] or hashlib.sha256(raw).hexdigest()!=expected_hash:raise ValueError('complete gzip')
 rows=[];previous=None;members=[set(),set(),set()];groups=[]
 for line in raw.splitlines(keepends=True):
  row=decode(line);i=len(rows)
  if set(row)!=set('ordinal group_ordinal sample_position key pair_record_index image_index stroke_index role payload_read_permission no_writer_identity_inferred'.split()) or io.canonical(row)!=line or type(row['ordinal'])!=int or row['ordinal']!=i or type(row['group_ordinal'])!=int or row['group_ordinal']!=i//2 or type(row['sample_position'])!=int or row['sample_position']!=2+i%2 or row['role']!=io.ROLE or row['payload_read_permission']!='CLOSED' or row['no_writer_identity_inferred'] is not True:raise ValueError('selection frame/role')
  key=row['key']
  if type(key)!=list or len(key)!=3 or key[0]!='Latin':raise ValueError('key')
  for v in key:
   if type(v)!=str or not 1<=len(v)<=1024 or v in ('.','..') or any(c in ('/','\\',':') or ord(c)<32 or ord(c)==127 for c in v):raise ValueError('component')
  current=tuple(v.encode('utf8') for v in key)
  if previous is not None and current<=previous:raise ValueError('order')
  previous=current
  for j,field in enumerate(['pair_record_index','image_index','stroke_index']):
   value=row[field]
   if type(value)!=int or value<0 or value>65534 or value in members[j]:raise ValueError('indices')
   members[j].add(value)
  rows.append(row);groups.append(key[1])
 if len(rows)!=n or len(set(groups))!=g or any(groups[2*j]!=groups[2*j+1] for j in range(g)):raise ValueError('full cohort/group counts')
 old=old_load(pilot,pilot_hash)
 for field in ['image_index','stroke_index']:
  if any(row[field] in [r[field] for r in old] for row in rows):raise ValueError('pilot overlap')
 if [io.sha(d[k]) for k in ['path','receipt']]!=before:raise ValueError('selection changed')
 return rows
