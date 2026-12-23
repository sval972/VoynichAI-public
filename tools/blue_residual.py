"""Audit signed deviations using only the pinned header census. No images."""
from fractions import Fraction as F
from collections import defaultdict
from pathlib import Path
import math,json,hashlib,itertools
p=Path('reports/blue/denominators.json')
b=p.read_bytes()
assert hashlib.sha256(b).hexdigest()=='2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53'
t=json.loads(b)
for which in ('listed','paired'):
    groups=defaultdict(list)
    for name,r in t['roster'].items():
        if not r['listed'] or which=='paired' and t['decisions'][name[1:-1]]!='pair':continue
        for label in ('all',r['split'],r['quire'],r['split']+'/'+r['quire']):
            groups[label,name[-1]].append(r['residual'])
    print(which,'recto / verso, count : sum : mean : below -1 : above 1')
    for label in sorted({s for s,f in groups}):
        values=[]
        for f in 'rv':
            d=groups[label,f]
            values.append(f'{len(d)}:{sum(d):+.3f}:{sum(d)/len(d):+.3f}:{sum(v< -1 for v in d)}:{sum(v>1 for v in d)}' if d else '-')
        print(label,*values)
    assert sum(len(groups['all',f]) for f in 'rv')==dict(listed=79,paired=56)[which]

for small in range(1,6):
    for d in range(1,4):
        # two pixels per row. Exhaustive masks, addition and deletion are inverses.
        for z in itertools.product(range(2),repeat=2*(small+d)):
            a=F(sum(z[:small*2]),small*2)
            b=F(sum(z),len(z))
            limit=F(d,small+d)
            assert abs(b-a)<=limit and abs(math.sqrt(a)-math.sqrt(b))<=math.sqrt(limit)+1e-14

for d in (1,2,3):
    full=550
    for profile in ('uniform','edge','paper'):
        mask=[36 if profile!='edge' else 0]*(full-d)
        mask+=[dict(uniform=36,edge=360,paper=0)[profile]]*d
        a=F(sum(mask[:-d]),(full-d)*360)
        b=F(sum(mask),full*360)
        print(d,profile,round(float(b-a),7),round(math.sqrt(b)-math.sqrt(a),7))
print('PASS')
