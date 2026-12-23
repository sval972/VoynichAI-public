import gzip,zlib,hashlib
from tools import E1016_io as io
from tools.E1000_frame_A import parse
from tools.E1010_selection_A import load as old_load
def load(d,expected_hash,n,g,pilot,pilot_hash):
 assert type(n)is int and type(g)is int and n==2*g and 1<=g<=26 and io.local(d['path']).stat().st_size<=262144
 assert set(d)==set('path receipt path_SHA256 receipt_SHA256'.split()) and io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256'];assert io.local(d['receipt']).stat().st_size<=4096;r=io.read(d['receipt']);assert set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split()) and r['status']=='COMPLETE' and type(r['rows'])is int and r['rows']==n and type(r['decoded_bytes'])is int and 0<=r['decoded_bytes']<=131072 and type(r['compressed_bytes'])is int and r['compressed_bytes']==io.local(d['path']).stat().st_size and r['compressed_SHA256']==d['path_SHA256'] and r['decoded_SHA256']==expected_hash
 decoder=zlib.decompressobj(31);guard=decoder.decompress(io.local(d['path']).read_bytes(),131073);assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(guard)<=131072
 with gzip.open(io.local(d['path']),'rb') as f:raw=f.read(131073)
 assert raw==guard and len(raw)==r['decoded_bytes'] and hashlib.sha256(raw).hexdigest()==expected_hash;rows=[parse(line) for line in raw.splitlines(keepends=True)];assert len(rows)==n and b''.join(io.canonical(row) for row in rows)==raw;previous=None
 for i,row in enumerate(rows):
  assert set(row)==set('ordinal group_ordinal sample_position key pair_record_index image_index stroke_index role payload_read_permission no_writer_identity_inferred'.split()) and type(row['ordinal'])is int and row['ordinal']==i and type(row['group_ordinal'])is int and row['group_ordinal']==i//2 and type(row['sample_position'])is int and row['sample_position']==2+i%2 and row['role']==io.ROLE and row['payload_read_permission']=='CLOSED' and row['no_writer_identity_inferred'] is True
  key=row['key'];assert type(key)is list and len(key)==3 and key[0]=='Latin' and all(type(v)is str and 1<=len(v)<=1024 and v not in ['.','..'] and not any(c in '/\\:' or ord(c)<32 or ord(c)==127 for c in v) for v in key);encoded=tuple(v.encode('utf8') for v in key);assert previous is None or previous<encoded;previous=encoded
  for field in ['pair_record_index','image_index','stroke_index']:assert type(row[field])is int and 0<=row[field]<=65534
 assert len({row['key'][1] for row in rows})==g and all(rows[2*j]['key'][:2]==rows[2*j+1]['key'][:2] for j in range(g));old=old_load(pilot,pilot_hash)
 for field in ['pair_record_index','image_index','stroke_index']:assert len({row[field] for row in rows})==n
 for field in ['image_index','stroke_index']:assert not ({row[field] for row in rows}&{row[field] for row in old})
 assert io.sha(d['path'])==d['path_SHA256'] and io.sha(d['receipt'])==d['receipt_SHA256'];return rows
