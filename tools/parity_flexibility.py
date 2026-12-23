"""Deduce envelopes solely from released anonymous parity totals. No row access."""
import json
from pathlib import Path
from itertools import product

DATA=json.loads((Path(__file__).resolve().parents[1]/'reports'/'SHARED_PARITY_COUNTS.json').read_bytes())
GRID=(20,22,24,25,26,30,32)
BUDGET=(20,22,24,26,30)
ALLOW=(0,1,5,10)
PANEL=('ALL','EQUAL','UNEQUAL')


def extrema(n,first,last,valid,drop):
    """All integer nonincreasing convex continuations satisfying supplied inequalities."""
    # State = current value, last drop. Keep states reachable from first point.
    reach=[{(first,n)}]
    for k in range(20,last):
        possibilities=set()
        for value,old in reach[-1]:
            for delta in range(drop.get(k,0),min(old,value,n//(k+2))+1):
                if valid(k+1,value-delta):
                    possibilities.add((value-delta,delta))
        assert possibilities
        reach.append(possibilities)
    assert valid(20,first)
    # Backward filter by exact path compatibility with the suffix.
    for i in range(len(reach)-2,-1,-1):
        steps={}
        for smaller,d in reach[i+1]:
            steps[smaller+d]=min(steps.get(smaller+d,n+1),d)
        reach[i]={state for state in reach[i] if steps.get(state[0],n+1)<=state[1]}
        assert reach[i]
    return [(min(z[0] for z in states),max(z[0] for z in states)) for states in reach]


def infer(row,j):
    n,_,minimum,values=row
    known={k:r[j] for k,r in zip(GRID,values)}
    drop={} if j==0 else {k:r[2] for k,r in zip(GRID,values)}
    def valid(k,f):
        return (known.get(k,f)==f and
                all((f<=n*p//100)==(k>=m) for p,m in zip(ALLOW,minimum[j])))
    return extrema(n,known[20],38,valid,drop)


def merge(a,b,c):
    return [tuple(max(x,y+z) for x,y,z in zip(u,v,w)) for u,v,w in zip(a,b,c)]


def spans(n,values):
    return [[20+next(i for i,z in enumerate(values) if z[j]<=n*p//100) for p in ALLOW] for j in (0,1)]


def report():
    for v in ('IT','ZL'):
        rows=[DATA[v+'_EVA '+p] for p in PANEL]
        assert rows[0][0]==sum(r[0] for r in rows[1:])
        for j in (0,1):
            vals=[infer(row,j) for row in rows]
            merged=merge(*vals)
            for row,p,values in zip(rows,PANEL,vals):
                assert spans(row[0],values)==[[max(20,x) for x in row[2][j]]]*2
            n=rows[0][0]
            print(v,('common','local')[j],n,'threshold range',spans(n,merged))
            print('budget',*[n*p//100 for p in ALLOW])
            for k in BUDGET:
                lo,hi=spans(n,merged)
                print(k,*(str(l) if l==h else str(l)+'..'+str(h) for l,h in merged[k-20:k-17]),
                      'd floor',*(max(x-k,0) for x in lo),
                      'deviant',*(max(0,merged[k-20][0]-n*p//100) for p in ALLOW))
            for k in GRID:
                assert merged[k-20][0]==merged[k-20][1]


def checks():
    # Small integer convex sequences, independently brute-forced.
    for start in range(7):
        for cap in range(5):
            paths=[]
            for tail in product(range(start+1),repeat=4):
                path=(start,*tail)
                d=[x-y for x,y in zip(path,path[1:])]
                if tail[-1]==0 and tail[1]<=cap and d==sorted(d,reverse=True) and min(d)>=0 and max(d)<=3:
                    paths.append(path)
            if paths:
                ans=extrema(75,start,24,lambda k,z:(k!=24 or z==0) and (k!=22 or z<=cap),{})
                assert ans==[(min(c),max(c)) for c in zip(*paths)]
    # An arbitrary alternative map for a *whole* sign can affect many rows
    # but one fixed difference only adds one parity column.
    def span(a):
        s={0}
        for x in a:
            s|={z^x for z in s}
        return s
    assert len(span([1,1,1,1]))==2 and len(span([1,2,3]))==4
    assert len(span([1,2,4]))==8
    for ids in product(range(4),repeat=4):
        base=[1,2]
        rows=[base[i%2] ^ (4 if z&1 else 0) ^ (8 if z&2 else 0) for i,z in enumerate(ids)]
        assert len(span(rows))<=2**(2+2)
    print('checks passed')


if __name__=='__main__':
    assert __debug__
    checks()
    report()
