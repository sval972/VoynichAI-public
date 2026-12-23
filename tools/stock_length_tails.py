"""Finite arithmetic using published width floors only. No path, data or solver inputs."""
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from time import process_time

KS=(2,4,6,7,8,20,22,24,26,44)
# T and (d,L) from E2389 and E2393 reports.
PANELS={
    'agreed':(1733,((0,66),(1,66),(35,55))),
    'agreed atomic':(1733,((0,67),(1,67),(35,56))),
    'Caesar':(1733,((0,198),)),
    'Vitruvius':(1733,((0,264),)),
    'Hand3':(883,((0,50),)),
    'Hand3 atomic':(883,((0,51),)),
}
EXTRA={
    'IT':(1829,((0,70),(1,69),(37,58))),
    'IT atomic':(1829,((0,71),(1,71),(37,59))),
    'ZL':(1818,((0,70),(1,70),(37,58))),
    'ZL atomic':(1818,((0,72),(1,71),(37,60))),
}


def exps(bits):
    return tuple(i for i in range(bits.bit_length()) if bits>>i&1)


def combine(bits,offsets):
    ans=0
    for i in offsets:
        ans|=bits<<i
    return ans


@lru_cache(None)
def best(K,L):
    assert K>=2 and L>=2
    m=0
    while K**(m+1)<L:
        m+=1
    assert K**m<L<=K**(m+1)
    choices={}
    for mask in range(1,1<<(m+1)):
        seq=exps(mask)
        cost=sum(K**j for j in seq)
        if cost<L:
            choices[mask]=(seq,L-1-cost)
    pairs={}
    for i,j in combinations_with_replacement((x for x in choices if x&1),2):
        mask=combine(i,choices[j][0])
        val=choices[i][1]+choices[j][1]
        if mask not in pairs or val>pairs[mask][0]:
            pairs[mask]=(val,i,j)
    bound=[(0,()) for _ in range(3*m+1)]
    for h,(seq,rem) in choices.items():
        if not h&2:
            continue
        for pair,(slack,i,j) in pairs.items():
            mask=combine(pair,seq)>>1
            # Count initial ones: lengths 1 through s, independent of length zero.
            s=(mask^(mask+1)).bit_length()-1
            assert 0<s<=3*m
            if h&1:
                capacity=slack+rem
            elif rem==0:
                capacity=0
            else:
                capacity=rem+max(0,slack-1)
            v=capacity+1
            if v>bound[s][0]:
                bound[s]=(v,(choices[i][0],choices[j][0],seq))
    for s in range(3*m-1,0,-1):
        if bound[s+1][0]>bound[s][0]:
            bound[s]=bound[s+1]
    return bound


def direct_credit(K,L,sets):
    # Independent witness check by listing all subfamilies receiving whole words.
    costs=[sum(K**i for i in x) for x in sets]
    if max(costs)>=L:
        return 0
    best_credit=0
    for active in product((False,True),repeat=3):
        residual=[L-1-costs[j]-int(0 not in sets[j] and any(active[t] for t in range(3) if t!=j))
                  for j in range(3)]
        if min(residual)>=0:
            best_credit=max(best_credit,sum(r for r,b in zip(residual,active) if b))
    return best_credit+1


def tails(K,T,rows):
    memo=[(d,L,best(K,L)) for d,L in rows]
    s=c=0
    out=[]
    while True:
        count=max(0,T-c)
        value,proof=count,()
        if s:
            for d,L,b in memo:
                if s<len(b) and b[s][0] and d+b[s][0]>value:
                    inc,sets=b[s]
                    assert direct_credit(K,L,sets)==inc
                    assert set(range(1,s+1))<={sum(v) for v in product(*sets)}
                    value,proof=d+inc,(d,L,sets)
        assert value<=T and (not out or out[-1][1]>=value)
        if not value:
            assert not count
            assert all(not any(x[0] for x in b[s:]) for d,L,b in memo)
            return out
        out.append((count,value,proof))
        s+=1
        c+=K**s


def verify():
    checked=0
    for K,L in product((2,3,4),range(2,13)):
        b=best(K,L)
        m=(len(b)-1)//3
        universe=range(m+1)
        choices=[x for n in range(1,m+2) for x in combinations(universe,n)]
        explicit=[0]*(3*m+1)
        for sets in combinations_with_replacement(choices,3):
            sums={sum(x) for x in product(*sets)}
            credit=direct_credit(K,L,sets)
            checked+=1
            for s in range(1,3*m+1):
                if s not in sums:
                    break
                explicit[s]=max(explicit[s],credit)
        assert explicit==[v for v,_ in b]
    assert direct_credit(2,4,((0,1),(0,1),(1,)))==2 # sole recipient, no own padding
    assert direct_credit(2,3,((0,),(0,),(1,)))==1  # no room for empty in last
    assert direct_credit(2,2,((0,),(0,),(1,)))==0  # equality with L
    assert {sum(x) for x in product((0,2),(0,1),(1,))}==set(range(1,5))
    # Exhaustive finite words. Independent widths by cuts on every survivor set.
    @lru_cache(None)
    def width(ws):
        paths=[[(w[:a],w[a:b],w[b:]) for a in range(len(w)+1)
                for b in range(a,len(w)+1)] for w in ws]
        return min(max(len(set(role)) for role in zip(*x)) for x in product(*paths))
    pool=('a','b','aa','bb','ab','ba')
    trials=0
    for n in range(1,7):
        for inventory in combinations(pool,n):
            rows=[(d,min(width(y) for y in combinations(inventory,n-d)))
                  for d in range(n) if n-d>1]
            rows=[(d,L) for d,L in rows if L>=2]
            for K in (2,3):
                floor=tails(K,n,rows)
                for book in combinations(('',)+pool,K):
                    seen=set()
                    for s in range(4):
                        seen.update(''.join(x) for x in product(book,repeat=s))
                        actual=len(set(inventory)-seen)
                        assert actual >= (floor[s][1] if s<len(floor) else 0)
                        trials+=1
    # Higher widths: independent witnesses via fresh one-letter demands.
    # Each such type requires its own literal even when outputs may be erased.
    for n in range(4,40):
        for K in (2,3,4):
            rows=[(d,1+(n-d+2)//3) for d in range(n-2)]
            for s,(_,floor,_) in enumerate(tails(K,n,rows)):
                assert floor <= (n if not s else n-K)
    assert {''.join(x) for x in product(('a','aa'),repeat=2)}=={'aa','aaa','aaaa'}
    assert ''.join(('', 'aa'))=='aa'
    print('independent triples and tiny tails',checked,trials)


def table(panels):
    gain=False
    for name,(T,rows) in panels.items():
        for k in KS:
            seq=tails(k,T,rows)
            base=sum(c for c,v,w in seq)
            total=sum(v for c,v,w in seq)
            gain|=total>base
            print(name,k,base,total,'%.4f'%(total/T),','.join(str(v) for c,v,w in seq))
    return gain


if __name__=='__main__':
    if not __debug__:
        raise SystemExit(81)
    verify()
    if table(PANELS):
        table(EXTRA)
    print('cpu',process_time())
