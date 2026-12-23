"""Invented short checks, including an explicit fractional optimum worse than any parse."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from itertools import product,combinations,combinations_with_replacement
import string_price as price
import string_price_audit as audit
import free_hull_limits as limits


def paths(w):
    if not w:
        yield ()
    for n in range(1,len(w)+1):
        for rest in paths(w[n:]):
            yield (w[:n],)+rest


def oracle(words, k):
    return min((sum(map(len, p)) for p in product(*map(paths,words))
                if len(set(t for row in p for t in row))<=k), default=None)


def lengths(words,k):
    sizes=list(map(len,words))
    opts=[]
    for steps in combinations(range(1,max(sizes)+1),min(k,max(sizes))):
        cost=[0]
        for m in range(1,max(sizes)+1):
            cost.append(min([cost[m-s]+1 for s in steps if m>=s],default=float('inf')))
        opts.append(sum(cost[m] for m in sizes))
    return min(opts)


def books(words,k,forced=()):
    best, witness=None,None
    extra = sorted({w[i:j] for w in words for j in range(1,len(w)+1)
                    for i in range(j)}-set(forced))
    for add in combinations(extra,min(len(extra),k-len(forced))):
        p = price.tile(words,set(add)|set(forced))
        if p is not None:
            q = audit.tiling(words,k,p)
            if best is None or q<best:
                best, witness = q,p
    return best,witness


def fractional():
    # Each mandatory one-letter word forces an entry. Triangle edges share a vertex.
    words=[b'a',b'b',b'c',b'd']+2*[b'abc',b'bca',b'cab',b'abd',b'bcd',b'cad']
    mass=[(t,1,[(4+j+i,z) for i,z in slots for j in (0,6)])
          for t,slots in [(b'ab',[(0,0),(2,1),(3,0)]),(b'bc',[(1,0),(0,1),(4,0)]),
                          (b'ca',[(2,0),(1,1),(5,0)]),(b'abd',[(3,0)])]]
    # Complete each half-mass layer with the remaining singleton incidences.
    for letter in words[:4]:
        for layer in range(2):
            single=[]
            for i,w in enumerate(words):
                for z,x in enumerate(w):
                    hits=sum((j==i and start<=z<start+len(t)) for t,_,ss in mass if len(t)>1 for j,start in ss)
                    if bytes([x])==letter and hits<=layer:
                        single.append((i,z))
            mass.append((letter,1,single))
    val=audit.relaxation(words,6,mass,2)
    p=[10]*4+([2,1,2]*3+[2]*9)*2
    proof=dict(prices=p,scale=2,numerator=val,lower=29)
    assert val==58 and audit.verify(words,6,proof)==29
    opt,_=books(words,6,words[:4])
    assert opt==30
    print('gap: fractional and integral units',val//2,opt)


def main():
    samples=[bytes(w) for n in range(1,4) for w in product(range(2),repeat=n)]
    tally=[0]*5
    for pair in combinations_with_replacement(samples,2):
        for k in range(4):
            opt,cuts=books(pair,k)
            assert opt==oracle(pair,k)
            assert opt is None or lengths(pair,k)<=opt
            n=sum(map(len,pair))
            for p in ([1]*n, [0]*n, [((i*11+k)%13)-6 for i in range(n)]):
                val,_=price.evaluate(price.index(pair),k,p,3)
                lo=audit.verify(pair,k,dict(prices=p,scale=3,numerator=val,lower=-(-val//3)))
                assert opt is None or lo<=opt
            cert=price.search(pair,k,60,opt)
            lo=audit.verify(pair,k,cert)
            assert opt is None or lo<=opt
            tally[0]+=1
            tally[1]+=opt is not None
            tally[2]+=lo==opt
            tally[3]+=opt is None and lo>n
            tally[4]+=opt is None and lo<=n
    print('tiny checks, feasible, exact feasible, proved infeasible, unresolved infeasible',tally)
    fractional()
    for words,k in [([b'a',b'b']+[b'ab']*20+[b'ac'],3),
                    ([b'a',b'b',b'aa',b'aaa',b'aaaaa',b'abab'],3),
                    ([b'aaaaa',b'aaaa',b'aaaaaa'],2),
                    ([b'a',b'b',b'ab',b'ba'],2),
                    ([b'a',b'b'],1)]:
        opt, witness = books(words,k)
        proof=price.search(words,k,800,opt)
        low=audit.verify(words,k,proof)
        n=sum(map(len,words))
        simple=price.evaluate(price.index(words),k,[1]*n,1)[0]
        assert opt is None or simple<=low<=opt
        print('K,N,words,lengths,simple,dual,actual,steps', k,n,len(words),lengths(words,k),simple,low,opt,proof['steps'])
        if n==44:
            assert low==opt==43 and audit.tiling(words,k,witness)==43
    # Signed prices on overlapping copies, including a negative letter.
    for n in range(1,8):
        for p in product((-2,0,3),repeat=n):
            for entry in price.index([b'a'*n]):
                t,at,_=entry
                brute=max(sum(sum(p[i:i+len(t)])-1 for i in subset) for m in range(len(at)+1)
                          for subset in combinations(at,m)
                          if all(b>=a+len(t) for a,b in zip(subset,subset[1:])))
                assert price.bid(list(price.accumulate(p,initial=0)),1,entry)[-1]==brute
    print('signed overlap ok',limits.check())


if __name__=='__main__':
    assert __debug__
    guard=limits.start()
    main()
    guard.set()
