"""Render audited aggregates only. Never consult individual profile terms."""
import json,csv,math
from fractions import Fraction as F
from pathlib import Path
from hashlib import sha256
out=Path(__file__).resolve().parents[1]/'reports/herb_contrast'
for k,v in json.loads((out/'run/audit.json').read_bytes()).items():
    if sha256((out/k).read_bytes()).hexdigest()!=v: raise ValueError(k)
def render(name,rows):
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=max(rows,key=len),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:f'{float(v):.9g}' if isinstance(v,F) else v for k,v in r.items()})
cells='H1 P1 H2 B2'.split()
def vector(prefix,values,keys=cells):
    return {prefix+k:F(v) for k,v in zip(keys,values,strict=True)}
def stats(o):
    return dict(weight=F(o['weight']),**vector('',o['scores'],['HH','HB','PH','PB']),D=F(o['D']))
def controls(o):
    return {c+'_'+k:F(v) for c,g in o['controls'].items() for k,v in g.items()}
results=[]
terms=[]
for w,a in json.loads((out/'run/contrasts.json').read_bytes()).items():
    for arm,bag in a['arms'].items():
        for k,r in bag.items():
            t=dict(view=w,mask=arm,omit=k,support=r['supported'])
            for c in cells:t[c+'_sheets'],t[c+'_tokens']=r['cells'][c]
            results.append(t)
            o=r['out']
            if not o:continue
            t.update(**stats(o),n=o['n_shapes'],**vector('HH_minus_',o['margins'],['HB','PH']),
                     **vector('outside_',o['outside']),**vector('trim_',o['trim']))
            if k!='full':continue
            t.update(controls(o))
            for z,b in o['table'].items():
                terms.append(dict(view=w,mask=arm,shape=z,**stats(b),**vector('mass_',b['masses']),**controls(b)))
            print(w,arm,[round(float(t[x]),5) for x in 'HH HB PH PB D weight'.split()],
                  [round(float(t['outside_'+x]),4) for x in cells],
                  [round(float(t['trim_'+x]),4) for x in cells])
            for c in ('shape','occupancy'):
                print(c,*[round(float(t[c+'_'+x]),5) for x in 'mean low high forced singleton'.split()],
                      round(math.sqrt(t[c+'_variance']),5))
render('comparisons.csv',results)
render('shapes.csv',terms)
