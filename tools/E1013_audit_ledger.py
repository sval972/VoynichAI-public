from fractions import Fraction as F
import json
from tools import E1013_io as io
def check(v,source):
 e=v['ledger'];p=io.local(e['path']);assert p.stat().st_size==e['bytes']<=2*2**20 and io.sha(e['path'])==e['SHA256'];raw=p.read_bytes();assert raw.endswith(b'\n');records=[json.loads(line) for line in raw.splitlines(keepends=True)];assert b''.join(io.canonical(r) for r in records)==raw
 if v['status']=='UNSUPPORTED':assert v['projection'] is None and len(records)==1 and records[0]==dict(kind='unsupported',reason=v['private_error']);return raw
 assert v['status']=='COMPLETE';cells=[r for r in records if r['kind']=='cell'];means=[r for r in records if r['kind']=='mean'];assert len(cells)==1024 and len(means)==256 and records==cells+means and v['projection']['cell_count']==1024 and v['projection']['mean_count']==256
 expected=[(t,i,d,c) for t in range(8) for i in range(8) for d in range(8) for c in range(2)];assert [(r['trajectory'],r['image'],r['orientation'],r['value']) for r in cells]==expected
 images=[]
 for e in source['samples']:assert io.sha(e['path'])==e['SHA256'];images.append((e['width'],e['height'],io.local(e['path']).read_bytes()))
 scores={}
 for r,key in zip(cells,expected):
  w,h,plane=images[r['image']];assert r['n']==len(r['mapped']) and 1<=r['n']<=4096 and r['area']==w*h and r['k']==plane.count(r['value']) and all(type(x)is int and type(y)is int and 0<=x<w and 0<=y<h for x,y in r['mapped']);hits=sum(plane[y*w+x]==r['value'] for x,y in r['mapped']);assert hits==r['hits'];score=F(hits*w*h-r['n']*r['k'],r['n']*(w*h-r['k']));assert r['score']==[score.numerator,score.denominator];scores[key]=score
 assert [(r['mask'],r['orientation'],r['value']) for r in means]==[(m,d,c) for m in range(16) for d in range(8) for c in range(2)]
 optima=[]
 for m in range(16):
  items=[]
  for r in means[m*16:(m+1)*16]:
   d,c=r['orientation'],r['value'];s=sum((scores[t,t^(1 if m>>(t//2)&1 else 0),d,c] for t in range(8)),F(0))/8;assert r['mean']==[s.numerator,s.denominator];items.append((s,d,c))
  best=max(s for s,d,c in items);optima.append(dict(mask=m,score=[best.numerator,best.denominator],choices=[[d,c] for s,d,c in items if s==best]))
 assert optima==v['projection']['optima'];primary=all(F(*optima[0]['score'])>F(*e['score']) for e in optima[1:]);secondary=all(scores[t,t,d,c]>0 for d,c in optima[0]['choices'] for t in range(8));assert primary==v['projection']['primary'] and secondary==v['projection']['secondary'];return raw
