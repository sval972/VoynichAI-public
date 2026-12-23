# Local pure-function snapshot of the released mixture and marginal rules.
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
from itertools import islice, combinations, permutations
from math import log, perm
import itertools
from random import Random
import numpy as np

MAX_COMPLETIONS=100000
BATCH=256
ALPHA=26

def array(s):return np.array([ord(c)-97 for c in s],dtype=np.int32)

def law(chunks,alphabet=26):
    f=np.zeros(alphabet);b=np.zeros((alphabet,alphabet));t=np.zeros((alphabet,alphabet,alphabet))
    for v in chunks:
        np.add.at(f,v,1);np.add.at(b,(v[:-1],v[1:]),1);np.add.at(t,(v[:-2],v[1:-1],v[2:]),1)
    u=(f+1)/(f.sum()+alphabet)
    bp=(b+4*u)/(b.sum(axis=1)[:,None]+4)
    p=(t+8*bp[None,:,:])/(t.sum(axis=2)[:,:,None]+8)
    assert np.max(abs(p.sum(axis=2)-1))<1e-14 and abs(sum(u)-1)<1e-14
    return f,u,p

def fit(v,ref,ts):
    hist,logs=ref[:2]
    rank=np.lexsort((np.arange(26),-np.bincount(v,minlength=26)))
    freq=np.empty(26,dtype=np.int32)
    freq[rank]=np.lexsort((np.arange(26),-hist))
    starts=[freq.copy()];rng=Random(20261206)
    for n in (4,8):
        p=freq.copy()
        for _ in range(n):
            i,j=rng.sample(range(26),2)
            p[i],p[j]=p[j],p[i]
        starts.append(p)
    starts.append(np.array(rng.sample(range(26),26),dtype=np.int32))
    swaps=np.tile(np.arange(26,dtype=np.int32),(326,1))
    for r,(i,j) in enumerate(itertools.combinations(range(26),2),1):
        swaps[r,i],swaps[r,j]=j,i
    terms,weight=np.unique(ts,axis=0,return_counts=True)
    args=[swaps[:,k] for k in terms.T]
    choices=[]
    for p in starts:
        for _ in range(65):
            vals=logs[p[args[0]],p[args[1]],p[args[2]]]@weight
            best=int(vals.argmax())
            if not best:break
            p=p[swaps[best]]
        choices.append((int(logs[tuple(p[ts].T)].sum()),tuple(map(int,p))))
    high=max(x for x,_ in choices)
    leaders=sorted({p for x,p in choices if x==high})
    seen=sorted(set(map(int,v)))
    tie=len({tuple(p[i] for i in seen) for p in leaders})>1
    return [(list(leaders[0]),high/len(ts)/1e6,tie),(freq.tolist(),float(logs[tuple(freq[ts].T)].mean()/1e6),False)]

def models(chunks, alphabet=26):
    chunks = [np.asarray(s, dtype=int) for s in chunks]
    tri = law(chunks, alphabet)[2]
    counts = np.zeros((alphabet,) * 4)
    for v in chunks:
        np.add.at(counts, (v[:-3], v[1:-2], v[2:-1], v[3:]), 1)
    four = (counts + 8 * tri[None, :, :, :]) / (counts.sum(axis=-1, keepdims=True) + 8)
    assert np.max(abs(four.sum(axis=-1) - 1)) < 1e-14
    return np.log(tri), np.log(four)

def fragment(raw,widths):
    assert len(raw)==sum(widths)
    return list(np.split(np.asarray(raw,dtype=int),np.cumsum(widths)[:-1]))

def events(lines):
    return np.concatenate([np.stack((s[:-2],s[1:-1],s[2:])) for s in lines],axis=1)

def copy_scores(donors,lines,alphabet=26):
    donor=np.concatenate(donors);n=len(donor)
    ends=np.cumsum(list(map(len,donors)))-1
    eligible=np.ones(n,dtype=bool);eligible[ends]=False
    origins=np.arange(n)[eligible]
    emit=np.where(np.arange(alphabet)[:,None]==donor,.98,.02/(alphabet-1))
    scores=[]
    for line in lines:
        prob=np.full(n,1/n);v=0.
        for i,y in enumerate(line):
            if i:
                following=np.full(n,(.125+.875*prob[ends].sum())/n)
                following[origins+1]+=.875*prob[origins]
                prob=following
            weighted=prob*emit[y];mass=weighted.sum();prob=weighted/mass
            if i>=2:v+=log(mass)
        scores.append(v)
    return scores

def registry(prefix,universe):
    assert len(universe)==ALPHA and len(set(universe))==ALPHA
    seen=list(dict.fromkeys(prefix))
    if not set(seen)<=set(universe):
        return None
    return {a:i for i,a in enumerate(seen+[v for v in universe if v not in seen])}

def references(source,adm_widths):
    out={}
    for m,ts in source.items():
        training=[array(s) for triple in ts[:12] for s in triple]
        frequency=law(training)[0];M=models(training);integer=np.rint(M[0]*1e6).astype(np.int64)
        windows=[events(fragment(array(s[j:j+144]),adm_widths)) for triple in ts[12:]
                 for s in triple for j in range(0,len(s)-143,144)]
        assert len(windows)==15
        out[m]=dict(model=M,integer=integer,frequency=frequency,
                    floor=sorted(float(integer[tuple(t)].mean()/1e6) for t in windows)[1])
    return out

def need(ok):
    if not ok:
        raise ValueError("practice integrity check")

def lse(values):
    return float(np.logaddexp.reduce(values))

def leader_search(v,ref,events):
    # Same four starts, candidate traversal, stopping and integer objective as actual_geometry_sign_practice.fit.
    n=26
    rank=np.lexsort((np.arange(n),-np.bincount(v,minlength=n)))
    freq=np.empty(n,dtype=np.int32)
    freq[rank]=np.lexsort((np.arange(n),-ref["frequency"]))
    starts=[freq.copy()]
    rng=Random(20261206)
    for width in (4,8):
        key=freq.copy()
        for _ in range(width):
            i,j=rng.sample(range(n),2)
            key[i],key[j]=key[j],key[i]
        starts.append(key)
    starts.append(np.array(rng.sample(range(n),n),dtype=np.int32))
    swaps=np.tile(np.arange(n,dtype=np.int32),(326,1))
    for row,(i,j) in enumerate(combinations(range(n),2),1):
        swaps[row,i],swaps[row,j]=j,i
    terms,counts=np.unique(events.T,axis=0,return_counts=True)
    args=[swaps[:,col] for col in terms.T]
    table=ref["integer"]
    scores=[]
    for k in starts:
        for _ in range(65):
            strengths=table[k[args[0]],k[args[1]],k[args[2]]]@counts
            choice=int(strengths.argmax())
            if not choice:break
            k=k[swaps[choice]]
        scores.append((int(table[tuple(k[events])].sum()),tuple(map(int,k))))
    best=max(x for x,_ in scores)
    return best,sorted({key for x,key in scores if x==best})

def neighborhood(leaders,seen):
    found=set()
    for key in leaders:
        found.add(tuple(key[:seen]))
        for i,j in combinations(range(len(key)),2):
            if i>=seen:continue
            k=list(key)
            k[i],k[j]=k[j],k[i]
            found.add(tuple(k[:seen]))
    return sorted(found)

def fitted(lines,ref):
    v=np.concatenate(lines)
    seen=len(set(v))
    need(set(v)==set(range(seen)))
    t=events(lines)
    best,leaders=leader_search(v,ref,t)
    baseline=fit(v,(ref["frequency"],ref["integer"]),t.T)[0]
    need(best/t.shape[1]/1e6==baseline[1] and tuple(baseline[0])==leaders[0])
    need(baseline[2]==(len({k[:seen] for k in leaders})>1))
    keys=np.asarray(neighborhood(leaders,seen),dtype=int)
    weights=ref["integer"][tuple(keys[:,idx] for idx in t)].sum(axis=1,dtype=np.int64)
    return dict(best=best,leaders=len(leaders),keys=keys.tolist(),scores=weights.tolist())

def event_indices(lines, fourgram):
    # Grade begins each line with one trigram. Admission uses trigrams at every event.
    tri=np.array([tuple(row[i-2:i+1]) for row in lines for i in
                  (range(2,3) if fourgram else range(2,len(row)))],dtype=int).T
    four=np.array([tuple(row[i-3:i+1]) for row in lines for i in range(3,len(row))],dtype=int).reshape(-1,4).T
    return tri,four

def likelihood(lines,bank,model,fourgram):
    tri,four=event_indices(lines,fourgram)
    n=model[0].shape[0]
    s=len(bank["keys"][0])
    active=sorted(set(np.concatenate(lines))-set(range(s)))
    count=perm(n-s,len(active))
    if count>MAX_COMPLETIONS:return None,count
    # For each partial key all compatible full keys have equal multiplicity per active assignment.
    terms=[]
    trigrams,fourgrams=model
    for key in bank["keys"]:
        free=sorted(set(range(n))-set(key))
        orders=permutations(free,len(active))
        blocks=[]
        while batch:=list(islice(orders,BATCH)):
            ks=np.zeros((len(batch),n),dtype=np.intp)
            ks[:,:s]=key
            if active:ks[:,active]=batch
            values=trigrams[tuple(ks[:,idx] for idx in tri)].sum(axis=1)
            if fourgram and four.shape[1]:
                values+=fourgrams[tuple(ks[:,idx] for idx in four)].sum(axis=1)
            blocks.append(lse(values))
        terms.append(lse(blocks)-log(count))
    scores=np.asarray(bank["scores"],dtype=float)/1e6
    return lse(scores+terms)-lse(scores),count

def mirror(raw,order):
    trans={v:i for i,v in enumerate(order)}
    return np.array([trans[v] for v in raw],dtype=int)

def mass_bounds(histogram, common_max, precision):
    """Bound a sum of scaled exponentials; the common softmax divisor cancels."""
    with localcontext() as ctx:
        ctx.prec = precision
        lo = hi = Decimal(0)
        for score, count in histogram:
            x = Decimal(score - common_max).scaleb(-6)
            weight = x.exp()  # correctly rounded at ctx.prec
            ctx.rounding = ROUND_FLOOR
            lo += max(Decimal(0), weight.next_minus()) * count
            ctx.rounding = ROUND_CEILING
            hi += weight.next_plus() * count
        return lo, hi

def unique_mode(images, scores):
    buckets = defaultdict(Counter)
    for letter, score in zip(images, scores, strict=True):
        buckets[letter][score] += 1
    classes = defaultdict(list)
    for letter, hist in buckets.items():
        classes[tuple(sorted(hist.items()))].append(letter)
    precision = max(32, len(str(max(scores) - min(scores))) + 8)
    while len(classes) > 1:
        intervals = {h: mass_bounds(h, max(scores), precision) for h in classes}
        best_lower = max(lo for lo, hi in intervals.values())
        classes = {h: letters for h, letters in classes.items()
                   if intervals[h][1] >= best_lower}
        precision *= 2
    winners = next(iter(classes.values()))
    return winners[0] if len(winners) == 1 else None

def read_ordered(raw_handles, seen_order, bank, admitted):
    """Caller supplies exactly the selected language's unchanged prefix bank."""
    if not admitted:
        return [None for _ in raw_handles]
    keys, scores = bank["keys"], bank["scores"]
    if (not keys or len(keys) != len(scores) or any(type(s) is not int for s in scores)
            or len(set(seen_order)) != len(seen_order)
            or any(len(k) != len(seen_order) or len(set(k)) != len(k) for k in keys)
            or len(set(map(tuple, keys))) != len(keys)):
        raise ValueError("invalid prefix bank")
    calls = {handle: unique_mode([k[i] for k in keys], scores)
             for i, handle in enumerate(seen_order)}
    return [calls.get(handle) for handle in raw_handles]

