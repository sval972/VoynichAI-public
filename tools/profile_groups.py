"""E2448 count transitions and potential cross-group comparisons.

No panel or group roster. State variables count *types* of unit only.
"""
from itertools import product
from collections import Counter,defaultdict
from fractions import Fraction
from pathlib import Path
from math import comb
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import profile_pairs as pp


def flow():
    # Joint losses from 9 TT, 2 VV, 15 TV, 14 T (includes combined), 8 V.
    # Each consecutive variable counts sheets, not individual assignments.
    for a,b,c,d,e,f,g in product(range(3),repeat=7):
        if a+b+c+d+e+f+g!=2:
            continue
        # a,c,e lose both; b,d lose one; f,g lose T or V on mixed
        for h in range(6):
            i=5-a-c-e-h
            if i<0:
                continue
            train_loss=2*a+b+e+f+h
            val_loss=2*c+d+e+g+i
            assert train_loss+val_loss==7
            yield (a,b,c,d,e,f,g,h,i), (train_loss, val_loss, 38-a-e-f-h,25-c-e-g-i,15-e-f-g)


def joint(opps):
    out={(0,0,0,0)}
    for n,mult,mixed in opps:
        # x = number of two-group sheets in band. u = size of smaller side.
        new=set()
        for x in range(mult+1):
            if x and n<2:
                continue
            choices={(0,0)}
            for _ in range(x):
                choices={(a+u*(n-u),b+u) for a,b in choices for u in range(1,n//2+1)}
            new.update((j+x,p+a,q+b,d+(x if mixed else 0)) for j,p,q,d in out
                       for a,b in choices)
        out=new
    return out


def pairs():
    # A single TRAIN-only mixed sheet has size two. The other mixed sheet
    # has 2+2 panels. In all split-shared sheets the split is the group.
    t=joint([(2,9,False),(2,1,True),(3,1,False),(4,8,False)])
    v=joint([(1,1,False),(2,6,False),(4,2,False)])
    t={x for x in t if x[0]==7}
    v={x for x in v if x[0]==2}
    return {(64+a+b,30+x+y,2+d) for _,a,x,d in t for _,b,y,_ in v}


def gcapacity(bank):
    # Only the anonymous joint sizes within a gathering matter.
    a,t,v=(bank[x] for x in pp.pc.SCOPES)
    by=defaultdict(Counter)
    for k in a:
        u,w=t.get(k,Counter()).total(),v.get(k,Counter()).total()
        by[pp.group(k)].update(['shared' if u*w else 'T' if u>=2 else 'V' if w>=2 else 'none'])
    types=Counter((int(bool(c['shared'])),c['T'],c['V']) for c in by.values())
    feasible={(0,0,0)}
    for (shared,n,m),reps in types.items():
        for _ in range(reps):
            feasible={(i+x,j+y,k+int(bool(shared or x+y))) for i,j,k in feasible
                      for x in range(n+1) for y in range(m+1) if i+x<=7 and j+y<=2}
    return types,sorted(k for i,j,k in feasible if i==7 and j==2)


def verify():
    raw=pp.pc.pinned()
    r=pp.pc.audit(raw)
    assert r['overlap']['sheet']['joint']==[[0,1,1],[0,2,6],[0,4,2],[2,0,10],
                                             [2,2,14],[3,0,1],[4,0,8],[4,2,1]]
    assert [r[k]['groups'] for k in pp.pc.SCOPES]==[67,41,26]
    assert [r[k]['sheet']['units'] for k in pp.pc.SCOPES]==[43,34,24]
    bank=pp.read()
    # Frequency-only certificate of which multiplicities supply unlike pairs.
    cats=Counter()
    for k,c in bank['all'].items():
        if len(c)>1:
            t,v=pp.splitparts(bank,[k],'cross')
            cats[t.total(),v.total(),pp.differing(pp.pattern(t),'I'),
                 pp.differing(pp.pattern(t,v),'I')]+=1
    assert cats==Counter({(2,2,1,2):1,(2,0,1,0):1})
    return gcapacity(bank)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('checks required')
    for i in [0,2,4,5]:
        kept=[(a,b) for a,b in flow() if b[:i]==(6,1,34,24,15)[:i]]
        print(i,len(kept),[(min(k),max(k)) for k in zip(*(b for a,b in kept))])
        if i==5:
            print([a for a,b in kept])
    for d in [2,3]:
        cases={(n,p) for n,p,y in pairs() if y==d}
        print(d, sorted({n for n,p in cases}), min(p for n,p in cases),max(p for n,p in cases),
              min(Fraction(d,n) for n,p in cases), max(Fraction(d,n) for n,p in cases))
    print(verify())
