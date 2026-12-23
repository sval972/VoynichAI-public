"""Bounds in a normalized invented coordinate system. Lengths only."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
from collections import Counter
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from six_controls import geometry
from six_frame import OUT,write,windows

@lru_cache(None)
def interval(n,j):
    k=n-1-j
    return (min(F(2*j+x,2*(j+x+2*k)) for x in [1,2]),
            F(2*j+1,2*n),
            max(F(4*j+x,2*(2*j+x+k)) for x in [1,2]))
def test():
    for n in range(1,11):
        for j in range(n):
            v=[F(2*sum(x[:j])+x[j],2*sum(x)) for x in product([1,2],repeat=n)]
            assert interval(n,j)==(min(v),F(2*j+1,2*n),max(v))
    assert interval(12,5)[0]<interval(13,5)[2]
    assert interval(12,5)[0]>interval(100,5)[2]

@lru_cache(None)
def pairs(n,l,L):
    assert L<=n<=l
    ct=Counter()
    for j in range(4,L-4):
        a,b,c=interval(n,j)
        x,y,z=interval(l,j)
        assert a<=b<=c and x<=y<=z and b>=y
        eq=b-y
        bound=max(c-x,z-a)
        assert eq<=bound and bound<=1
        ct['n']+=1
        ct['unequal']+=n!=l
        ct['reverse']+=n!=l and z>a
        ct['touch']+=n!=l and z==a
        ct['separate']+=n!=l and z<a
        ct['equal_width_sum']+=float(eq)
        ct['upper_sum']+=float(bound)
        ct['equal_width_max']=max(ct['equal_width_max'],float(eq))
        ct['upper_max']=max(ct['upper_max'],float(bound))
    return ct
def layout(v):
    out={k:Counter() for k in ('all','weighted_edges','adjacent')}
    sizes=Counter()
    for _,g,i in windows(v):
        seq=g['n'][i:i+6]
        for a,b in combinations(range(6),2):
            n,l=sorted([seq[a],seq[b]])
            sizes[n,l,min(seq),b-a]+=1
    for (n,l,L,d),freq in sizes.items():
        c=pairs(n,l,L)
        for group in ['all']+(['weighted_edges'] if d%2 else [])+(['adjacent'] if d==1 else []):
            t=out[group]
            for k,u in c.items():
                if k.endswith('_max'):t[k]=max(t[k],u)
                else:t[k]+=u*freq
    for t in out.values():
        assert t['reverse']+t['touch']+t['separate']==t['unequal']
        t['mean_equal']=t['equal_width_sum']/t['n']
        t['mean_bound']=t['upper_sum']/t['n']
    return out

if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['test'],['count'],['check'])
    test()
    if sys.argv[1]!='test':
        z={}
        for w in ('IT','ZL'):
            d=geometry()[w]
            z[w]=layout(d['layout'])
            for k,i in [('all',15),('weighted_edges',9),('adjacent',5)]:
                assert z[w][k]['n']==i*d['summary']['indices']
                print(w,k,dict(z[w][k]))
        if sys.argv[1]=='count':write('centers.json',z)
        assert json.loads((OUT/'centers.json').read_bytes())==z
