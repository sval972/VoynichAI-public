"""Independent check of realizability and certificate upper bounds on matches."""
from collections import Counter
from itertools import combinations

def verify(panels,r,capacity=30):
    items=r['construction']['items'];keys=r['construction']['maps']
    assert len(keys)==len(panels)
    room=len(items);slots=Counter(map(tuple,items))
    counts=[]
    for p,k in zip(panels,keys,strict=True):
        labels={x for w in p for x in w}
        assert labels==set(range(len(k))) and len(set(k))==len(k)
        # Greedily consume a separate matching slot for every physical occurrence.
        unused=slots.copy()
        for w in p:
            v=tuple(sorted(k[l] for l in w))
            assert unused[v]>0
            unused[v]-=1
        assert len(p)<=room
        counts.append(Counter(tuple(sorted(w.count(l) for l in set(w))) for w in p))
    hist=sum(max(c[v] for c in counts) for v in set().union(*counts))
    assert hist==r['histogram']
    lower=max(capacity,hist,max(map(len,panels)))
    def type_sig(w):return sorted(Counter(w).values())
    for proof in r['pair_proofs']:
        a,b=[panels[i] for i in proof['panels']]
        nodes=[(i,j) for i in range(len(a)) for j in range(len(b)) if type_sig(a[i])==type_sig(b[j])]
        def can(u,v):
            i,j=nodes[u];k,l=nodes[v]
            if i==k or j==l:return False
            def marks(first,second):
                return Counter((first.count(x),second.count(x)) for x in set(first+second))
            return marks(a[i],a[k])==marks(b[j],b[l])
        def check(t,active):
            if t[0]==0:
                bins=t[1];allv=[v for row in bins for v in row]
                assert len(allv)==len(active) and set(allv)==active
                assert all(not can(u,v) for row in bins for u,v in combinations(row,2))
                return len(bins)
            tag,v,yes,no=t
            assert tag==1 and v in active
            return max(1+check(yes,{u for u in active if can(u,v)}),check(no,active-{v}))
        bound=check(proof['tree'],set(range(len(nodes))))
        assert proof['upper']==bound
        lower=max(lower,len(a)+len(b)-bound)
    assert lower<=room and r['interval']==[lower,room]
    status='excluded' if lower>capacity else 'constructed' if room<=capacity else 'unresolved'
    assert status==r['decision']
    return status
