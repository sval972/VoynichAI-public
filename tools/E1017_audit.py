import gzip,json
from fractions import Fraction as F
from tools import E1017_io as io
def ledger(d,cap):
 r=io.read(d['receipt']);assert r['status']=='COMPLETE' and type(r['decoded_bytes'])is int and r['decoded_bytes']<=cap and io.local(d['path']).stat().st_size==r['compressed_bytes'] and io.sha(d['path'])==r['compressed_SHA256']
 with gzip.open(io.local(d['path']),'rb') as f:raw=f.read(cap+1)
 assert len(raw)<=cap and len(raw)==r['decoded_bytes'] and __import__('hashlib').sha256(raw).hexdigest()==r['decoded_SHA256'];rows=[json.loads(line) for line in raw.splitlines(keepends=True)];assert len(rows)==r['rows'] and b''.join(io.canonical(row) for row in rows)==raw;return rows,raw
def check(v,inputs,n,groups,dimensions):
 docs,docraw=ledger(v['ledgers']['documents'],8*2**20);pixels,pixraw=ledger(v['ledgers']['pixels'],2**20);assert len(docs)==len(pixels)==n and len(v['private_images'])==n;images=[];counts=[];total=0
 for i in range(n):
  doc,image=docs[i],pixels[i];es,ds=inputs['members'][i*2:i*2+2];assert doc['ordinal']==image['ordinal']==i and doc['source_SHA256']==ds['SHA256'] and doc['source_bytes']==ds['bytes'] and image['source_SHA256']==es['SHA256'] and image['source_bytes']==es['bytes'];parsed=doc['parse'];counts.append(parsed['summary']['rows'] if parsed['grammar'] is True else None)
  if parsed['grammar'] is True:assert parsed['complete_accounting'] is True and b''.join(bytes.fromhex(row['raw_hex']) for row in parsed['lines'])==io.local(ds['path']).read_bytes()
  if image['condition'] is True:
   assert [image['width'],image['height']]==dimensions and image['plane_bytes']==dimensions[0]*dimensions[1];private=v['private_images'][i];assert private['ordinal']==i
   for suffix in ['plane','packed','filters']:
    e=private[suffix];path=io.local(e['path']);assert path.is_relative_to(io.local(v['assets'])) and path.stat().st_size==e['bytes'] and io.sha(e['path'])==e['SHA256']
   plane=io.local(private['plane']['path']).read_bytes();assert len(plane)==image['plane_bytes'] and io.sha(private['plane']['path'])==image['plane_SHA256'] and set(plane)<={0,1} and plane.count(0)==image['zeros'] and plane.count(1)==image['ones'];images.append(plane);total+=len(plane)
  else:images.append(None)
 assert total<=2**20;p=v['projection'];docflags=[d['parse']['grammar'] for d in docs];pixflags=[r['condition'] for r in pixels];assert p['pairs']==n and p['groups']==groups and p['all_formats_ready']==all(f is True for f in docflags+pixflags)
 for prefix,flags in [('pixel',pixflags),('grammar',docflags)]:assert [p[prefix+'_'+suffix] for suffix in ['ready','failed','unknown']]==[sum(f is True for f in flags),sum(f is False for f in flags),sum(f is None for f in flags)]
 scoreraw=grouparaw=None
 if p['mapping_status']=='READY':
  assert p['all_formats_ready'] is True;scores,scoreraw=ledger(v['ledgers']['scores'],8*2**20);group_rows,grouparaw=ledger(v['ledgers']['groups'],131072);assert len(scores)==p['score_cells']==groups*4 and len(group_rows)==groups and [(r['group'],r['trajectory'],r['image']) for r in scores]==[(g,t,i) for g in range(groups) for t in [2*g,2*g+1] for i in [2*g,2*g+1]];exact=[]
  w,h=dimensions
  for r in scores:
   plane=images[r['image']];assert r['n']==counts[r['trajectory']]==len(r['mapped']) and r['area']==w*h and r['k']==plane.count(0) and all(type(x)is int and type(y)is int and 0<=x<w and 0<=y<h for x,y in r['mapped']);hits=sum(plane[y*w+x]==0 for x,y in r['mapped']);assert hits==r['hits'];s=F(hits*w*h-r['n']*r['k'],r['n']*(w*h-r['k']));assert r['score']==[s.numerator,s.denominator];exact.append(s)
  margins=[];recorded=[]
  for g,row in enumerate(group_rows):
   a,b,c,d=exact[4*g:4*g+4];m=(a+d-b-c)/2;assert row==dict(group=g,recorded=[[a.numerator,a.denominator],[d.numerator,d.denominator]],swapped=[[b.numerator,b.denominator],[c.numerator,c.denominator]],margin=[m.numerator,m.denominator]);margins.append(m);recorded.extend([a,d])
  assert p['primary']==all(m>0 for m in margins) and p['secondary']==all(s>0 for s in recorded) and p['positive_margins']==sum(m>0 for m in margins) and p['nonpositive_margins']==sum(m<=0 for m in margins) and p['positive_recorded']==sum(s>0 for s in recorded) and p['nonpositive_recorded']==sum(s<=0 for s in recorded) and p['minimum_margin']==[min(margins).numerator,min(margins).denominator] and p['minimum_recorded']==[min(recorded).numerator,min(recorded).denominator]
 else:assert p['mapping_status'] in ['NOT_ELIGIBLE_FORMAT','UNSUPPORTED'] and p['primary'] is None and p['secondary'] is None and 'scores' not in v['ledgers'] and 'groups' not in v['ledgers']
 for e in inputs['members']:assert io.local(e['path']).stat().st_size==e['bytes'] and io.sha(e['path'])==e['SHA256']
 return (docraw,pixraw,scoreraw,grouparaw,images)
