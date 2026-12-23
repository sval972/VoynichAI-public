"""F/G. Four positions ordered far-left, near-left, near-right, far-right."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import accumulate, product
from statistics import mean

def locations(r,slots):
    # Examine only selected seams, once the entire denominator contract passes.
    ends=accumulate(map(len,r['segments'][:-1]))
    used={k:('1' if tag=='certain' else '?') for k,tag in
          zip(ends,r['boundaries'],strict=True) if k in slots}
    return ''.join(used.get(k,'0') for k in slots)

def evaluate(x,y):
    assert len(x)==len(y)==4 and not (set(x+y)-set('01?'))
    parts=[]
    for positions in ((1,2),(0,3)):
        r=Counter()
        for k in positions:
            opts={(a,b) for a in ('01' if x[k]=='?' else x[k]) for b in ('01' if y[k]=='?' else y[k])}
            for what,t in [('it',('1','0')),('zl',('0','1'))]:
                r[what+'0']+=int(opts=={t})
                r[what+'1']+=int(t in opts)
            r['d0']+=int(all(a!=b for a,b in opts))
            r['d1']+=int(any(a!=b for a,b in opts))
            for c in '01':r['fill'+c]+=int(x[k].replace('?',c)!=y[k].replace('?',c))
        parts.append(r)
    n,f=parts
    grid=tuple(str(a)+str(b) for a in range(n['d0'],n['d1']+1) for b in range(f['d0'],f['d1']+1))
    return dict(near=n,far=f,grid=grid,
                delta=[n['d0']-f['d1'],n['d1']-f['d0'],n['fill0']-f['fill0'],n['fill1']-f['fill1']])

def group(rows,key):
    z=defaultdict(list)
    for meta,r in rows:z[meta[key]].append((meta,r))
    return z

def summary(rows):
    sheets=group(rows,'sheet')
    if not rows:return None
    def vector(items):
        return [Q(sum(r['delta'][j] for m,r in items),2*len(items)) for j in range(4)]
    T=[vector(s) for s in sheets.values()]
    flat=vector(rows)
    result=dict(rows=len(rows),sheets=len(T),gatherings=len(group(rows,'q')),
                equal_row=list(map(str,flat)),equal_sheet=[str(mean(v)) for v in zip(*T)])
    for k in ('near','far'):
        counts=Counter()
        for _,r in rows:counts.update(r[k])
        result[k]=dict(counts)
        result[k+'_rates']=[str(Q(counts[z],2*len(rows))) for z in ['d0','d1','fill0','fill1']]
    result['cells']={t:[sum(r['grid']==(t,) for m,r in rows),sum(t in r['grid'] for m,r in rows)]
                     for t in (str(i)+str(j) for i in range(3) for j in range(3))}
    return result

def table(rows):
    out={'full':summary(rows)}
    for k in ['sheet','q','room','split']:
        out[k]={v:summary(A) for v,A in group(rows,k).items()}
        if k in ['sheet','q']:out['omit_'+k]={v:summary([a for a in rows if a[0][k]!=v]) for v in out[k]}
    return out

def gate(data):
    s=data['strict']
    return dict(threshold=Q(s['full']['equal_sheet'][0])>=Q(1,20),
                deletions=all(v and Q(v['equal_sheet'][0])>0 for k in ('omit_sheet','omit_q') for v in s[k].values()),
                combined=Q(data['combined']['full']['equal_sheet'][0])>0)
