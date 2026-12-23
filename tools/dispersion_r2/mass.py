"""Own signs and exact prior masses. Only shifts, factors and published totals."""
from fractions import Fraction as F
from math import gcd,prod
ARMS = ((1,), (1,16), (2,8))
# Bit 1 rejects common, bit 2 rejects wide. Order: neither, common only, wide only, both.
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


def check(rows,K,signs):
    # Stable order by descending length supplied by caller. Drop constants.
    rows = [factor(w,(1,)) for o,w in rows if len(w)>1]
    require(sum(signs)==len(rows) and len(signs)==3)
    tabs = list(options(rows,K))
    quotas = bands(tabs,signs)
    reach = histogram(tabs,rows,K,signs,quotas,True)
    require(reach)
    flat = [tuple((k,0,p) for k,s,p in t) for t in tabs]
    all_counts = (len(rows),0,0)
    limits = bands(flat,all_counts)
    laws = []
    for arm in ARMS:
        book = [factor(w,arm) for w in rows]
        whole = histogram(flat,book,K,all_counts,limits)
        part = histogram(tabs,book,K,signs,quotas)
        total = poly(book)[K]
        require(sum(whole.values())==total and part.keys()==reach.keys())
        require(all(0<n<=whole[j] for j,n in part.items()))
        laws.append(tuple({j:F(n,total) for j,n in h.items()} for h in (whole,part)))
    return laws,reach,list(map(len,tabs))
