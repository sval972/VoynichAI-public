import json,math
from tools import E1013_io as io
def load(d):
 assert len(d['samples'])==8
 trajectories=d['trajectories'];p=io.local(trajectories['path']);assert p.stat().st_size==trajectories['bytes']<=4*2**20 and io.sha(trajectories['path'])==trajectories['SHA256'];raw=p.read_bytes();records=[json.loads(line) for line in raw.splitlines(keepends=True)];assert len(records)==8 and b''.join(io.canonical(r) for r in records)==raw;points=[]
 for i,r in enumerate(records):
  assert r['ordinal']==i and r['parse']['grammar'] is True;rows=[]
  for line in r['parse']['lines']:
   if line['kind']=='ROW':
    v=line['values'];assert len(v)==3
    for n,q in v:assert type(n)is int and type(q)is int and q>0 and math.gcd(n,q)==1
    rows.append(v[:2])
  assert len(rows)==r['parse']['summary']['rows'] and 1<=len(rows)<=4096;points.append(rows)
 images=[];e=d['pixel_ledger'];assert io.local(e['path']).stat().st_size==e['bytes']<=2**20 and io.sha(e['path'])==e['SHA256'];b=io.local(e['path']).read_bytes();entries=[json.loads(line) for line in b.splitlines(keepends=True)];assert len(entries)==8 and b''.join(io.canonical(r) for r in entries)==b
 for i,(r,e) in enumerate(zip(entries,d['samples'])):
  assert r['ordinal']==e['ordinal']==i and r['condition'] is True and r['width']==e['width'] and r['height']==e['height'] and r['plane_bytes']==e['bytes']==e['width']*e['height']<=16384 and r['plane_SHA256']==e['SHA256'] and io.local(e['path']).stat().st_size==e['bytes'] and io.sha(e['path'])==e['SHA256'];plane=io.local(e['path']).read_bytes();assert set(plane)<={0,1} and plane.count(0)==r['zeros'] and plane.count(1)==r['ones'];images.append((e['width'],e['height'],plane))
 return points,images
