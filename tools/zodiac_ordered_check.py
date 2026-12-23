"""Independent finite check of the same pooled inequalities at 30. No panel guesses."""
import itertools as it
import json,sys,os,threading,time
from pathlib import Path
from hashlib import sha256
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parent))
import zodiac_ordered_stock as frozen


def binary(x):
    return len(x),tuple(a==b for a,b in it.combinations(x,2))


def options(w, chart, rev):
    start=[set() for _ in range(len(w)+1)]
    start[0].add('')
    for i in range(1,len(w)+1):
        for c,s in chart.items():
            if w[:i].endswith(s):
                start[i].update(z+c for z in start[i-len(s)])
    return frozenset(min(binary(z),binary(z[::-1])) if rev else binary(z) for z in start[-1])


def independent(rev):
    from tools.zodiac_profile_sensitivity import CROSS,page_bounds
    raw=Path('results/E2315/producer_AGREE.json').read_bytes()
    assert sha256(raw).hexdigest()==frozen.PIN
    data=json.loads(raw)
    low=page_bounds(data,'single')
    pools=[]
    for g in data.values():
        n=len(g['pages'])
        for q in g['measurements']['single'].values():
            top=max([-((q['exceptions']-q['observed'])//n)]+
                    [low[x]-j for x,j in zip(g['pages'],q['per_page'],strict=True)])
            pool=[(options(k,CROSS,rev),v) for k,v in q['optimal_inventory'].items()]
            assert all(s for s,_ in pool)
            pools.append((n,top,pool))
    return pools


def initial(pools):
    cells={a for _,_,p in pools for a,_ in p}
    U=set().union(*cells)
    assert len(U)<100
    ids={t:i for i,t in enumerate(sorted(U))}
    stock=[(g,t,[(frozenset(ids[i] for i in a),n) for a,n in p]) for g,t,p in pools]
    S={s for _,_,p in stock for s,_ in p}
    tests=S|{x|y for x,y in it.combinations(S,2)}|{frozenset((i,)) for i in ids.values()}
    checks={}
    for z in tests:
        best=0
        for g,t,p in stock:
            inside=sum(m for a,m in p if not a-z)
            best=max([best,-(-inside//g),t-sum(m for a,m in p)+inside]+[m for a,m in p if not a-z])
        if best:checks[z]=best
    return stock,checks


def search(bounds,limit):
    # Exhaustive proof tree. Each unfinished inequality needs at least one
    # additional slot somewhere inside it. Branch on ALL members. Each
    # pruned leaf has disjoint residual demands exceeding the remaining budget.
    ordered=sorted(bounds,key=lambda z:(len(z),-bounds[z],sorted(z)))
    visited=set()
    def visit(a):
        sig=tuple(sorted(a.elements()))
        if sig in visited:return None
        visited.add(sig)
        if len(visited)>20000:raise TimeoutError
        left=limit-len(sig);marked=set();first=None;score=Counter()
        for z in ordered:
            need=bounds[z]-sum(a[t] for t in z)
            if need<=0:continue
            if first is None:first=(z,need)
            if marked.isdisjoint(z):
                marked.update(z)
                left-=need
                if left<0:return None
            score.update(z)
        if first is None:return a
        z,d=first
        for t in sorted(z,key=lambda x:(-score[x],x)):
            b=a.copy();b[t]+=d if len(z)==1 else 1
            answer=visit(b)
            if answer is not None:return answer
    result=visit(Counter())
    return result,len(visited)


def solve(stock,bounds,k):
    count=0
    for i in range(99):
        cap,states=search(bounds,k)
        count+=states
        if cap is None:return dict(fits=False,states=count,rounds=i+1)
        assert cap.total()<=k and all(sum(cap[j] for j in s)>=v for s,v in bounds.items())
        new=frozen.deficient(stock,cap)
        if not new:
            frozen.check_cap(stock,cap)
            return dict(fits=True,size=cap.total(),states=count,rounds=i+1)
        for s in new:
            assert s not in bounds
            bounds[s]=frozen.demand(s,stock)
    raise TimeoutError


def test():
    assert binary('abca')==binary('xbtx') and binary('aab')!=binary('baa')
    abc=[frozenset(i for i in range(3) if 2**i & k) for k in range(1,8)]
    for b in it.product((1,2),repeat=len(abc)):
        d=dict(zip(abc,b))
        for k in range(2,7):
            found=search(d,k)[0] is not None
            assert found==any(all(sum(x[i] for i in s)>=v for s,v in d.items())
                              for x in it.product(range(3),repeat=3) if sum(x)<=k)
    print("640 small integer covers verified")


def run():
    def monitor():
        while True:
            time.sleep(.05)
            r=frozen.guard()
            if r['cpu']>=15 or r['elapsed']>=35 or r['bytes_peak']>=220*2**20:os._exit(74)
    with (frozen.BASE/'check.json').open('xb') as out:
        threading.Thread(target=monitor,daemon=True).start()
        frozen.charts()
        try:
            result={str(v):solve(*initial(independent(v)),30) for v in [True,False]}
        except Exception as ex:
            result=dict(unresolved=type(ex).__name__)
        result['resources']=frozen.guard()
        b=json.dumps(result,sort_keys=True).encode()+b'\n'
        assert len(b)<2048
        out.write(b)
        print(result)


if __name__=='__main__':
    assert sys.flags.isolated and __debug__ and sys.dont_write_bytecode and Path.cwd()==frozen.ROOT
    {'test':test,'check':run}[sys.argv[1]]()
