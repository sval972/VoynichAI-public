"""External-only feasibility for optimal deletions under strict phase continuity."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from math import ceil

def fixed(rows, order, witness=False):
    """Longest accepted subsequence with a free initial phase in each row."""
    pred = {c:order[i-1] for i,c in enumerate(order) if c is not None}
    retained = total = 0
    deleted, phases = [], []
    for i,row in enumerate(rows):
        best, last, previous = {}, {}, {}
        positions = []
        for j,c in enumerate(row):
            if c not in pred:
                continue
            total += 1
            size = best.get(pred[c],0)+1
            if witness:
                positions.append(j)
            if size > best.get(c,0):
                best[c] = size
                if witness:
                    previous[j] = last.get(pred[c])
                    last[c] = j
        end = max(best,key=best.get) if best else None
        retained += best.get(end,0)
        if witness:
            chain = set()
            j = last.get(end)
            while j is not None:
                chain.add(j)
                j = previous[j]
            phases.append(order.index(row[min(chain)]) if chain else None)
            deleted.extend((i,j) for j in positions if j not in chain)
    return total-retained, retained, deleted, phases


def options(rows, invisible):
    symbols = sorted(set("".join(rows)))
    ids = {s:1<<i for i,s in enumerate(symbols)}
    result = []
    for size in (1,2,3):
        if size == 1 and not invisible:
            continue
        for subset in combinations(symbols,size):
            orders = [(*subset,None)] if size == 1 else [subset]
            if size == 3:
                orders.append((subset[0],subset[2],subset[1]))
            d,r,o = min((fixed(rows,o)[:2] + (o,)) for o in orders)
            # An orientation with fewer deletions always keeps more of the identical mass.
            result.append((sum(ids[s] for s in subset),o,d,r))
    return symbols,result


def envelope(rows, invisible=True, exact_types=10):
    n = sum(map(len,rows))
    goal = (n+1)//2
    symbols, opts = options(rows,invisible)
    by_bit = {1<<i:[] for i in range(len(symbols))}
    for j,(mask,order,d,r) in enumerate(opts):
        for i in range(len(symbols)):
            if mask & (1<<i):
                by_bit[1<<i].append(j)
    all_mask = (1<<len(symbols))-1
    best = None
    if len(symbols) <= exact_types:
        @lru_cache(None)
        def solve(mask, need):
            if need <= 0:
                return 0,()
            if not mask:
                return n+1,()
            bit=mask & -mask
            value,path = solve(mask^bit,need)
            for j in by_bit[bit]:
                m,_,d,r = opts[j]
                if m & mask != m:
                    continue
                tail,rest = solve(mask^m,max(0,need-r))
                if tail+d < value:
                    value,path = tail+d,(j,*rest)
            return value,path
        value,path = solve(all_mask,goal)
        if value > n:
            return dict(n=n,target=goal,infeasible=True,proof="full integer recurrence")
        best=(value,path)
        lower=value
        dual=None
    else:
        # Fixed construction heuristics only set U; never a certificate of scarcity.
        for num,den in [(1,128),(1,32),(1,8),(1,2),(1,1),(2,1),(8,1),(128,1)]:
            for divide in (False,True):
                order=sorted(range(len(opts)),key=lambda j:(
                    (num*opts[j][3]-den*opts[j][2])/(opts[j][0].bit_count() if divide else 1),
                    opts[j][3],-j),reverse=True)
                mask=cost=ret=0
                selected=[]
                for j in order:
                    m,_,d,r=opts[j]
                    if m & mask:
                        continue
                    mask|=m
                    selected.append(j)
                    cost+=d
                    ret+=r
                    if ret>=goal:
                        if best is None or cost<best[0]:
                            best=cost,tuple(selected)
                        break
        lower=0
        dual=None
        # Integer dual certificate: 60*d >= u*r - sum_i price_i for EVERY option.
        for u in (1,3,6,12,24,40,60,90,120,180,300):
            price = {c:0 for c in symbols}
            for m,o,d,r in opts:
                share = max(0, (u*r-60*d+m.bit_count()-1)//m.bit_count())
                for c in o:
                    if c is not None:
                        price[c]=max(price[c],share)
            for c in symbols:
                bit=1<<symbols.index(c)
                price[c]=max([0]+[u*opts[j][3]-60*opts[j][2]-sum(price[t] for t in opts[j][1]
                                if t is not None and t!=c) for j in by_bit[bit]])
            assert all(60*d>=u*r-sum(price[c] for c in o if c is not None) for _,o,d,r in opts)
            lb = (u*goal-sum(price.values())+59)//60
            if lb>lower:
                lower,dual=lb,dict(u=u,scale=60,prices=price)
    res=dict(n=n,target=goal,lower=lower,upper=None,types=len(symbols),options=len(opts),dual=dual)
    if best is not None:
        cost,path=best
        dels,cycles=[],[]
        ret=0
        for j in path:
            _,o,_,_=opts[j]
            _,r,ds,ph=fixed(rows,o,True)
            dels.extend(ds)
            cycles.append(dict(order=list(o),phase=ph))
            ret+=r
        construction=dict(original_n=n,required=goal,retained=ret,cost=cost,deleted=dels,cycles=cycles)
        from tools.audit_cyclic_exception_cost import verify_construction
        verify_construction(rows,construction,invisible=invisible)
        assert lower<=cost
        res.update(upper=cost,witness=construction)
    return res
