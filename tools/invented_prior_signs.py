"""In-memory hypothetical allocations only. No observed-value argument, transport or reader."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product
from math import gcd, prod
from time import process_time
import sys

ARMS = ((1,), (1,16), (2,8))
# Bit 1 rejects common, bit 2 rejects wide. Order: neither, common only, wide only, both.
EXAMPLES = [
    (16,22,72,148,(14,0,2),21,37, set(range(8,67))|{68}),
    (16,22,72,148,(14,0,2),21,38, set(range(6,65))|{66}),
    (26,253,20,532,(22,4,0),31,162, set(range(28,317))),
    (26,253,20,532,(22,4,0),30,152, set(range(24,379))|{380})]


def require(ok):
    if not ok:
        raise ValueError("refused")


def poly(rows):
    a = [1]
    for row in rows:
        b = [0]*(len(row)+len(a)-1)
        for j,v in enumerate(row):
            for i,u in enumerate(a):
                b[i+j] += u*v
        a = b
    return a


def factor(row, arm):
    terms = [[n*r**k for k,n in enumerate(row)] for r in arm]
    den = prod(map(sum,terms))
    a = [sum(t[k]*(den//sum(t)) for t in terms) for k in range(len(row))]
    require(sum(a)==den*len(arm))
    d = gcd(*a)
    return tuple(n//d for n in a)


def options(rows,K):
    # Divide from the low end, retaining all coefficients through K.
    full = poly(rows)
    saved = {}
    for row in rows:
        if row not in saved:
            rest = []
            for i in range(K+1):
                a,b = divmod(full[i]-sum(row[j]*rest[i-j]
                             for j in range(1,min(i+1,len(row)))),row[0])
                require(not b and a>=0)
                rest.append(a)
            marginal = [(k,n*rest[K-k]) for k,n in enumerate(row) if k<=K and rest[K-k]]
            total = sum(n for k,n in marginal)
            require(total==full[K]>0)
            mean = F(sum(k*n for k,n in marginal),total)
            var = sum((k-mean)**2*n for k,n in marginal)/total
            base = F(sum(k*n for k,n in enumerate(row)),sum(row))
            saved[row] = tuple((k,0 if k>base else 1 if k<base else 2,
                                min(16,(k-mean)**2//var) if var else 0)
                               for k,n in marginal)
        yield saved[row]


def bands(tables,signs):
    # Min/max residual K achievable for each remaining sign census. Holes are OK.
    result = [{(0,0,0):(0,0)}]
    for table in tables[::-1]:
        out = {}
        for rem,(lo,hi) in result[-1].items():
            for k,s,_ in table:
                if rem[s]>=signs[s]:
                    continue
                key = rem[:s]+(rem[s]+1,)+rem[s+1:]
                a,b = out.get(key,(10**6,-1))
                out[key] = min(a,k+lo),max(b,k+hi)
        result.append(out)
    return result[::-1]


def histogram(tables,book,K,signs,bounds,track=False):
    # State is missing signs and missing total. Each list is indexed by exact J.
    dp = {(signs,K):[1]}
    for q,(tab,row) in enumerate(zip(tables,book,strict=True)):
        dest = {}
        groupbit = sum(len(t) for t in tables[:q])
        for (rem,h),series in dp.items():
            live = [(j,v) for j,v in enumerate(series) if v]
            for idx,(k,s,p) in enumerate(tab):
                if not rem[s]:
                    continue
                cnt = rem[:s]+(rem[s]-1,)+rem[s+1:]
                lo,hi = bounds[q+1].get(cnt,(1,-1))
                if not lo<=h-k<=hi:
                    continue
                key = (cnt,h-k)
                if key not in dest:
                    dest[key] = [0]*(16*(q+1)+1)
                other = dest[key]
                if track:
                    bit = 2 << (groupbit+idx)
                    for j,v in live:
                        other[j+p] |= v|bit
                else:
                    w = row[k]
                    for j,v in live:
                        other[j+p] += v*w
        require(len(dest)*(16*(q+1)+1)<=300000)
        dp = dest
    return {j:v for j,v in enumerate(dp.get(((0,0,0),0),())) if v}


def flags(j,u,l):
    return int(j>=u)+2*int(j<=l)


def summarize(hist,den,u,l):
    mass = sum(hist.values())
    require(0<mass<=den)
    out = [0]*4
    for j,x in hist.items():
        out[flags(j,u,l)] += x
    return F(mass,den),tuple(F(n,mass) for n in out)


def thresholds(tabs,rows,total):
    any_sign = [tuple((k,0,p) for k,s,p in t) for t in tabs]
    quotas = (len(tabs),0,0)
    free = bands(any_sign,quotas)
    cuts = []
    for arm,direction in zip(ARMS[:2],(1,-1)):
        book = [factor(w,arm) for w in rows]
        mass = histogram(any_sign,book,total,quotas,free)
        z = sum(mass.values())
        require(z==poly(book)[total])
        seen = 0
        cut = max(direction*j for j in mass)+1
        for j in sorted(mass,reverse=direction>0):
            seen += mass[j]
            if 20*seen>z:
                break
            cut = direction*j
        cuts.append(direction*cut)
    return tuple(cuts)


def calculate(panels,total,signs,u,l):
    require(type(total) is int and type(u) is int and type(l) is int)
    require(type(signs) is tuple and len(signs)==3 and all(type(t) is int and t>=0 for t in signs))
    require(type(panels) is tuple and len(panels)<=47)
    rows = []
    for o,w in panels:
        require(type(o) is int and 0<=o<=12676 and type(w) is tuple and 1<=len(w)<=121)
        require(all(type(v) is int and v>0 for v in w) and sum(w).bit_length()<=3890)
        total -= o
        if len(w)>1:
            rows.append(factor(w,(1,)))
    require(len(rows)==sum(signs)<=26 and prod(map(sum,rows)).bit_length()<=1326)
    require(0<=total<=sum(len(w)-1 for w in rows)<=799)
    rows.sort(key=len,reverse=True)
    tabs = list(options(rows,total))
    require(thresholds(tabs,rows,total)==(u,l))
    limits = bands(tabs,signs)
    require(signs in limits[0])
    feasible = histogram(tabs,rows,total,signs,limits,True)
    require(feasible)
    results = []
    for a in ARMS:
        weights = [factor(w,a) for w in rows]
        den = poly(weights)[total]
        hist = histogram(tabs,weights,total,signs,limits)
        require(hist.keys()==feasible.keys())
        results.append((hist,den,summarize(hist,den,u,l)))
    return results,feasible


def disclosure(feasible,u,l):
    # Coordinate support bits made possible by each flag pair, across all attainable J.
    base = 0
    bins = defaultdict(int)
    for j,b in feasible.items():
        base |= b
        bins[flags(j,u,l)] |= b
    return set(bins),any(b!=base for b in bins.values())


def direct(panels,total):
    # Tiny independent full product of probabilities with shifts, including constant factors.
    def normalized(o,w,r):
        p = tuple(n*r**(k+o) for k,n in enumerate(w))
        return {i+o:F(n,sum(p)) for i,n in enumerate(p)}
    def law(arm):
        q = []
        for o,w in panels:
            ps = [normalized(o,w,r) for r in arm]
            q.append({k:sum(t[k] for t in ps)/len(arm) for k in ps[0]})
        return {x:prod(t[k] for t,k in zip(q,x)) for x in product(*q) if sum(x)==total}
    laws = list(map(law,ARMS))
    common = laws[0]
    z = sum(common.values())
    scores = dict.fromkeys(common,0)
    counts = {x:[0]*3 for x in common}
    for i,(o,w) in enumerate(panels):
        mu = sum(x[i]*p for x,p in common.items())/z
        var = sum((x[i]**2)*p for x,p in common.items())/z-mu**2
        base = sum(k*p for k,p in normalized(o,w,1).items())
        for x in common:
            if var:
                scores[x] += min(16,int((x[i]-mu)**2/var))
            if len(w)>1:
                counts[x][0 if x[i]>base else 1 if x[i]<base else 2] += 1
    def region(probs,sign):
        return {j for j in scores.values() if
                20*sum(p for x,p in probs.items() if sign*scores[x]>=sign*j)<=sum(probs.values())}
    u,l = min(region(common,1),default=max(scores.values())+1),max(region(laws[1],-1),default=min(scores.values())-1)
    return laws,scores,counts,u,l


def tests():
    # Independent exact tail decisions, disclosure and sign-conditioned laws.
    n = impossible = 0
    patterns = [(), ((3,(5,)),), ((2,(1,4,1)),)*4,
                ((0,(1,19)),(3,(1,1))), ((0,(1,1000)),(0,(1,1))),
                ((2,(1,2,3)),(0,(2,5)),(8,(1,)),(4,(3,2,1)))]
    patterns += [tuple((i,w) for i,w in enumerate(p)) for p in product(((1,1),(2,1),(1,4,1)),repeat=3)]
    for panels in patterns:
        minimum = sum(o for o,w in panels)
        m = sum(len(w)>1 for o,w in panels)
        for K in range(minimum,minimum+sum(len(w)-1 for o,w in panels)+1):
            laws,score,counts,u,l = direct(panels,K)
            for a in range(m+1):
                for b in range(m+1-a):
                    s = a,b,m-a-b
                    good = {x:j for x,j in score.items() if tuple(counts[x])==s}
                    try:
                        res,bits = calculate(panels,K,s,u,l)
                    except ValueError:
                        assert not good
                        impossible += 1
                        continue
                    assert good and set(bits)==set(good.values())
                    cells,lost = disclosure(bits,u,l)
                    assert cells=={flags(j,u,l) for j in good.values()}
                    assert lost==any({x[i] for x,j in good.items() if flags(j,u,l)==c}!=
                                     {x[i] for x in good} for c in cells for i in range(len(panels)))
                    for law,(hist,den,(ps,cats)) in zip(laws,res,strict=True):
                        assert ps==sum(law[x] for x in good)/sum(law.values())
                        ref = defaultdict(F)
                        for x,j in good.items():
                            ref[j] += law[x]/sum(law.values())
                        assert {j:F(t,den) for j,t in hist.items()}==ref
                        assert all(cats[c]*ps==sum(p for j,p in ref.items() if flags(j,u,l)==c) for c in range(4))
                    n += 1
    # Inclusive 5%, clipping and sign information making rejection certain.
    p = patterns[3]
    law,js,counts,u,l = direct(p,sum(o for o,w in p)+1)
    assert set(js.values())=={0,32} and u==32 and min(law[0].values())*20==sum(law[0].values())
    assert calculate(patterns[2],12,(2,2,0),*direct(patterns[2],12)[-2:])[0][0][2]==(F(6,454),(0,1,0,0))
    # Flags alone determine the allocation of the two groups in this example.
    assert disclosure(calculate(p,4,(1,1,0),u,l)[1],u,l)[1]
    # Mixing per-group normalized tilts first differs from equal-weight averaging
    # after selecting K, even though the same K is used in both cases.
    a = ((0,(1,2)),(0,(1,3)))
    q = direct(a,1)[0][1]
    assert q[1,0]/sum(q.values())!=sum(F(2*i,2*i+3*j) for i,j in product((1,16),repeat=2))/4
    for args in [((),True,(0,0,0)),(((0,(1,0)),),0,(1,0,0)),(((0,(1,)),),1,(0,0,0)),
                 (((0,(1,)),),0,(0,0,1)),(((0,(1,)),),0,(0,0,0,0)),(((0,(1,)*122),),1,(1,0,0)),
                 (p,4,(1,1,0))]:
        try:
            calculate(*args,1,-1)
        except ValueError:
            continue
        raise AssertionError
    print("tiny feasible, impossible",n,impossible)


def frame(i):
    g,s,f,K,target,u,l,expected = EXAMPLES[i]
    top = (15,1) if g==16 else (40,0)
    q,h = top if i%2 else (0,0)
    stock = [(1,9,9,1)]*(s-q)+[(1,4,1)]*(f-h)
    groups = [stock[j::g-i%2] for j in range(g-i%2)]
    if i%2:
        groups.append([(1,9,9,1)]*q+[(1,4,1)]*h)
    return tuple((0,tuple(poly(a))) for a in groups),K,target,u,l,expected


def demo(i):
    rows,K,s,u,l,expected = frame(i)
    start = process_time()
    res,bits = calculate(rows,K,s,u,l)
    assert set(bits)==expected
    print(i,len(bits),disclosure(bits,u,l))
    for _,_,(p,v) in res:
        print("%.10g"%p,*(f"{float(x):.10g}" for x in v))
    print("CPU",round(process_time()-start,3),flush=True)
    return res


def paired(i):
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from invented_decision_couplings import bounds, single
    left,right = demo(i),demo(i+2)
    for (_,_,(s,a)),(_,_,(t,b)) in zip(left,right,strict=True):
        print("shared common, shared wide, neither shared")
        for bit in (1,2,0):
            def f(x,y):
                return bool(x&y&bit) if bit else not x&y
            lo,hi = bounds(a,b,F(1),f)
            if bit:
                assert (lo,hi)==single(F(1),F(1),a[bit]+a[3],b[bit]+b[3],F(1))
            print(f"[{float(lo):.9g},{float(hi):.9g}]")
        # In these inventions the two signs events can be disjoint.
        assert s+t<1


if __name__=="__main__":
    assert __debug__
    if len(sys.argv)==1:
        tests()
    elif sys.argv[1:] in (["balanced"],["uneven"]):
        paired(int(sys.argv[1]=="uneven"))
    else:
        for arg in sys.argv[1:]:
            assert arg in ("0","1","2","3")
            demo(int(arg))
