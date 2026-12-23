"""No observation reader. Internal comparisons before any permitted encoding."""
from fractions import Fraction as F
from math import gcd
from framing import require
import routing,mass,second,coupling
from output import LAWS,BOUND,probability,interval,verdicts,validate,canonical


def classify(full):
    codes = {j:0 for j in full[0]}
    for h,r in enumerate(full):
        require(set(r)==set(codes) and min(r.values())>0 and sum(r.values())==1)
        if h<2:
            s = F()
            for j in sorted(r,reverse=h==0):
                s += r[j]
                if s*20<=1:
                    codes[j] |= h+1
    return codes


def alarm(full,part,widths):
    # First bit: strict narrowing still leaving >1 value. Second: newly fixed.
    require(part & full==part and part&1)
    a = b = False
    full >>= 1
    part >>= 1
    for w in widths:
        mask = (1<<w)-1
        m,n = (full&mask).bit_count(),(part&mask).bit_count()
        require(0<n<=m)
        a |= 1<n<m
        b |= n==1<m
        part >>= w
        full >>= w
    require(not (part or full))
    return [a,b]


def inspect(result,reference):
    laws,bits,widths = result
    full,selected = zip(*laws)
    codes = classify(full)
    rhs = {j:int(20*sum(p for i,p in full[0].items() if i>=j)<=1)+
             2*int(20*sum(p for i,p in full[1].items() if i<=j)<=1) for j in codes}
    require(rhs==codes)
    rates = tuple(sum((p for j,p in row.items() if codes[j]&b),F())
                  for row in full for b in (1,2))
    kind = 'gap' if 0 in codes.values() else 'overlap' if 3 in codes.values() else 'partition'
    require(rates[0]<=F(1,20) and rates[3]<=F(1,20))
    formatted = tuple(probability(x).rstrip('!') for x in rates)
    require((formatted,min(rates[1:3])>=F(4,5),kind)==reference)
    qualified = 0
    choices = {}
    for j,b in bits.items():
        qualified |= b
        choices[codes[j]] = choices.get(codes[j],0)|b
    all_bits = (1<<(sum(widths)+1))-1
    cats = {str(c):alarm(qualified,b,widths) for c,b in choices.items()}
    # Independent set construction for every possible flags-only outcome.
    def values(region):
        return [{j for j in range(w) if region>>(1+sum(widths[:i])+j)&1}
                for i,w in enumerate(widths)]
    for c,region in choices.items():
        a = values(qualified)
        b = values(region)
        require(cats[str(c)]==[any(y<x and len(y)>1 for x,y in zip(a,b)),
                               any(len(y)==1<len(x) for x,y in zip(a,b))])
    output = dict(scores=sorted(bits),sign_alarm=alarm(all_bits,qualified,widths),categories=cats,laws={})
    raw = {}
    for name,row in zip(LAWS,selected,strict=True):
        require(row.keys()==bits.keys() and min(row.values())>0)
        s = sum(row.values())
        r = [sum((n for j,n in row.items() if codes[j]==i),F())/s for i in range(4)]
        require(sum(r)==1)
        output['laws'][name] = list(map(probability,[s]+r))
        raw[name] = s,r
    return output,raw


def flow(a,b,allowed):
    # Independent augmenting paths, exact capacities, residual edges.
    cap = [[F() for j in range(10)] for i in range(10)]
    for i in range(4):
        cap[8][i] = a[i]
        cap[i+4][9] = b[i]
        for j in range(4):
            cap[i][j+4] = F(1) if allowed(i,j) else F()
    total = F()
    while True:
        prev,queue = {8:None},[8]
        for i in queue:
            for j,n in enumerate(cap[i]):
                if n and j not in prev:
                    prev[j] = i
                    queue.append(j)
        if 9 not in prev:
            return total
        edges = []
        j = 9
        while j!=8:
            edges.append((prev[j],j))
            j = prev[j]
        d = min(cap[i][j] for i,j in edges)
        for i,j in edges:
            cap[i][j] -= d
            cap[j][i] += d
        total += d


def ranges(a,b):
    s,t = sum(a),sum(b)
    require(0<s<=1 and 0<t<=1)
    least = max(F(),s+t-1)
    out = {}
    for key,mask in zip(BOUND,(1,2,0),strict=True):
        def yes(i,j):
            return bool(i&j&mask) if mask else not (i&j)
        top = flow(a,b,yes)
        anti = flow(a,b,lambda i,j:not yes(i,j))
        require(top==coupling.capacity(a,b,yes) and
                anti==coupling.capacity(a,b,lambda i,j:not yes(i,j)))
        if least:
            bounds = coupling.bounds(a,b,least,yes)
            if mask:
                require(bounds==coupling.single(s,t,a[mask]+a[3],b[mask]+b[3],least))
        else:
            bounds = (int(not anti),int(bool(top)))
        out[key] = interval(*bounds)
    return out


def compare(panels,K,signs,reference):
    rows = sorted(panels,key=lambda r:len(r[1]),reverse=True)
    first = mass.check(rows,K-sum(o for o,w in rows),signs)
    # Cancel only groupwise GCD before independent unshifted check.
    reduced = [(o,tuple(x//gcd(*w) for x in w)) for o,w in rows]
    require(first==second.check(reduced,K,signs))
    return inspect(first,reference)


def run(read,objects,spec,sizes,deny,reference,limits):
    it = iter(routing.packets(read,objects))
    allowed = routing.train(next(it),sizes,deny)
    frames = routing.extract(next(it),allowed,spec)
    require(next(it,None) is None and set(frames)=={'ZL','IT'})
    out,raw,choices = {},{},{}
    for k,(panels,total) in frames.items():
        out[k],raw[k] = compare(panels,total,spec[k+'_EVA'][-1],reference[k])
        choices[k] = set(map(int,out[k]['categories']))
    out['logical'] = verdicts(choices)
    out['bounds'] = {}
    for law in LAWS:
        s,a = raw['ZL'][law]
        t,b = raw['IT'][law]
        out['bounds'][law] = dict(own=ranges(a,b),joint=ranges([s*x for x in a],[t*x for x in b]))
    return validate(canonical(out),'prior',limits)
