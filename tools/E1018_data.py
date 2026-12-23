import gzip,hashlib,json,zlib
from tools import E1018_io as io
def ledger(d,cap):
 assert io.local(d['receipt']).stat().st_size<=4096
 r=io.read(d['receipt']);assert set(r)==set('status rows decoded_bytes decoded_SHA256 compressed_bytes compressed_SHA256'.split()) and r['status']=='COMPLETE'
 for k in ['rows','decoded_bytes','compressed_bytes']:assert type(r[k])is int and 0<=r[k]<=cap
 path=io.local(d['path']);assert path.stat().st_size==r['compressed_bytes']<=cap and io.sha(d['path'])==r['compressed_SHA256'];b=path.read_bytes();decoder=zlib.decompressobj(31);plain=decoder.decompress(b,cap+1)
 assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and len(plain)<=cap
 with gzip.open(path,'rb') as f:assert f.read(cap+1)==plain
 assert len(plain)==r['decoded_bytes'] and hashlib.sha256(plain).hexdigest()==r['decoded_SHA256'];rows=[json.loads(line) for line in plain.splitlines(keepends=True)];assert len(rows)==r['rows'] and b''.join(io.canonical(row) for row in rows)==plain
 return rows,plain
def load(d,n,dimensions):
 assert type(n)is int and 1<=n<=52 and len(dimensions)==2 and all(type(x)is int and 1<=x<=128 for x in dimensions)
 docs,_=ledger(d['documents'],8*2**20);pixels,_=ledger(d['pixels'],2**20);assert len(docs)==len(pixels)==len(d['planes'])==n;cases=[]
 for i,(doc,pixel,e) in enumerate(zip(docs,pixels,d['planes'])):
  assert type(doc['ordinal'])is int and doc['ordinal']==pixel['ordinal']==i and doc['parse']['grammar'] is True and doc['parse']['complete_accounting'] is True and pixel['condition'] is True
  assert [pixel['width'],pixel['height']]==dimensions and io.local(e['path']).stat().st_size==e['bytes']==pixel['plane_bytes']==dimensions[0]*dimensions[1]<=16384 and io.sha(e['path'])==e['SHA256']==pixel['plane_SHA256']
  plane=io.local(e['path']).read_bytes();assert set(plane)<={0,1} and plane.count(0)==pixel['zeros'] and plane.count(1)==pixel['ones'];points=[line['values'][:2] for line in doc['parse']['lines'] if line['kind']=='ROW'];assert len(points)==doc['parse']['summary']['rows'] and 1<=len(points)<=4096
  cases.append((points,plane,dict(ordinal=i,document_source_SHA256=doc['source_SHA256'],image_source_SHA256=pixel['source_SHA256'],plane_SHA256=e['SHA256'])))
 return cases
def summarize(rows):
 assert 1<=len(rows)<=52 and [r['ordinal'] for r in rows]==list(range(len(rows)))
 for r in rows:
  assert all(type(r[k])is bool for k in ['empty','full','wide','tall','image_domain_valid','model_domain_valid']) and all(type(a['constant'])is bool for a in r['axes'])
 first=sum(r['axes'][0]['constant'] for r in rows);second=sum(r['axes'][1]['constant'] for r in rows);both=sum(all(a['constant'] for a in r['axes']) for r in rows);any_constant=first+second-both;image_valid=sum(r['image_domain_valid'] for r in rows)
 return dict(primary=0<any_constant<len(rows) and image_valid==len(rows),secondary=second==0,pairs=len(rows),constant_first=first,constant_second=second,constant_both=both,any_constant=any_constant,image_domain_valid=image_valid,image_domain_invalid=len(rows)-image_valid,model_domain_valid=sum(r['model_domain_valid'] for r in rows),model_scores_computed=0)
