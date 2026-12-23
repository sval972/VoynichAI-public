"""L. Independent receipt arithmetic only."""
from pathlib import Path
from math import sqrt
import json
d=Path(__file__).resolve().parents[1]/'reports/letter_site'
z=json.loads((d/'L.json').read_bytes())
lines=['# L | Invented omissions and repeated letters','',
'22 December 2026 · [Rules](KL.md) fixed at aa32498504 · [book counts](L.json). Each cell is a mean percentage ± one standard error over defined books, with their number in parentheses. Run 3 means at least three feasible placements. Omitted combinations have no support. The rates come from dependent panels on shared fixtures. They do not estimate transcription quality.','',
'Wrong means incorrect among issued links. Coverage is correct among truly unchanged adjacent pairs. Division coverage uses only those true pairs at a planted source division. The last column divides incorrect links by all shorter internal positions.','',
'Under genuine one-letter omission, requiring unchanged links in every minimum path made zero false correspondences. In the repeated-run condition that cost 12.69% abstention. Taking the first placement instead gave 4.71% wrong among issued links. Under clustered divisions and an omission beside a division, invariant recovery of division positions was 86.45%, below 92.99% across true pairs. The two-edit construction defeats invariance even when the displayed strings admit a one-deletion explanation. The copied replacement has the right appearance but a different source identity. Invariant matches then gave 3.94% wrong. No correction applied to any real comparison.','',
'|Divisions / deletion / choice / run|Coverage|Wrong|Abstain|Division coverage|Wrong per opportunity|','|---|---:|---:|---:|---:|---:|']
for k,B in sorted(z['books'].items(),key=lambda x:(not x[0].endswith('all'),x[0])):
    assert len(set(u[0] for u in B))==len(B)
    if k.endswith('all'):
        assert len(B)==40
        for b,*row in B:
            near=[x[1:] for v,G in z['books'].items() if v[:-1]==k[:-3] for x in G if x[0]==b]
            assert list(map(sum,zip(*near)))==row
    out=[]
    for j,(i,t) in enumerate([(4,2),(5,3),(3,1),(7,6),(5,1)]):
        a=[v[i]/v[t] for v in B if v[t]]
        n=len(a);p,m,e=z['stats'][k][j]
        assert p==n
        if not p:out.append('undefined');continue
        v=sum(a)/n
        if j==2:v=1-v
        assert abs(v-m)<1e-10
        if n>1:assert abs(sqrt(sum((x-sum(a)/n)**2 for x in a)/(n*(n-1)))-e)<1e-10
        out.append(f'{100*m:.2f} ± {100*e:.2f} ({n})' if e is not None else f'{100*m:.2f} (1)')
    lines.append('|'+k+'|'+'|'.join(out)+'|')
p=d/'L.md'
s=('\n'.join(lines)+'\n').encode()
if not p.exists():
    with p.open('xb') as h:h.write(s)
assert p.read_bytes()==s
print('verified',len(z['stats']))
