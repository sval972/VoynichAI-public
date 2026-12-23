"""No assessment records or labels. Only fitting counts, sorted candidate names and retained clues."""
import math,random
from collections import defaultdict,Counter
from functools import lru_cache
def shape(w):return (len(w),w[0],w[-1])
def pool(c):return (c[0],*shape(c[1]))
def collapse(C):
    d=defaultdict(Counter)
    for w,r in C.items():
        for c,n in r.items():d[w][pool(c)]+=n
    return d
def dimensions(C):
    row={w:sum(r.values()) for w,r in C.items()}
    col=Counter()
    inv=defaultdict(list)
    for w in sorted(C):
        for c,n in C[w].items():
            col[c]+=n;inv[c].append((w,n))
    return row,col,inv
def maps(row,seed,N):
    groups=defaultdict(list)
    for w in sorted(row):groups[shape(w),row[w].bit_length()-1].append(w)
    movable=[w for v in groups.values() if len(v)>1 for w in v]
    mass=lambda keys:sum(row[k] for k in keys)
    movements=dict(rows=len(row),mass=sum(row.values()),movable=len(movable),movable_mass=mass(movable),draws=[])
    permutations=[{k:k for k in row}]
    for j in range(N):
        rng=random.Random(seed+'/'+str(j))
        perm={}
        for v in groups.values():
            b=v.copy()
            if len(v)>1:rng.shuffle(b)
            perm.update(zip(v,b))
        assert set(perm.values())==row.keys()
        moved=[w for w in movable if perm[w]!=w]
        movements['draws'].append([len(moved),mass(moved)])
        permutations.append(perm)
    return permutations,movements
def prediction(C,questions,seed,N,pooled=False):
    if pooled:C=collapse(C)
    row,col,inv=dimensions(C)
    total=sum(row.values())
    perms,move=maps(row,seed,N)
    # Map each terminal profile back to the row to which it was assigned.
    back=[{v:k for k,v in p.items()} for p in perms]
    @lru_cache(None)
    def reach(w):
        link=defaultdict(float)
        for u,n in sorted(C[w].items()):
            factor=n/row[w]/col[u]
            for z,t in inv[u]:link[z]+=factor*t
        assert abs(math.fsum(link.values())-1)<1e-10
        return dict(link)
    @lru_cache(None)
    def scores(w,c):
        assert col[c]>0 and (pooled or not C[w].get(c))
        u=reach(w)
        last=[(z,n/row[z]) for z,n in inv[c]]
        t=[math.fsum(u.get(p[z],0)*s for z,s in last) for p in back]
        assert min(t)>=0 and max(t)<=1+1e-10
        return [math.log2((col[c]/total+x)*.5) for x in t],t[0]==0
    result=[]
    for names,gaps in questions:
        terms=[]
        zeros=0
        degrees=[]
        assert len(names)==len(gaps)==2 and all(gaps)
        for i,gap in enumerate(gaps):
            for clue in gap:
                c=pool(clue) if pooled else clue
                degrees.append(col[c])
                for j,w in enumerate(names):
                    vals,missing=scores(w,c)
                    terms.append(vals if i==j else [-v for v in vals])
                    zeros+=int(missing)
        delta=[math.fsum(v) for v in zip(*terms,strict=True)]
        result.append((delta,zeros,degrees))
    if N:move['changed']=[sum(abs(x[j+1]-x[0])>1e-12 for x,_,_ in result) for j in range(N)]
    reach.cache_clear();scores.cache_clear()
    return result,move
def predict(C,questions,seed,N=39):
    for words,gaps in questions:
        assert len(set(words))==2 and shape(words[0])==shape(words[1])
        assert all(not C[w].get(c) for gap in gaps for c in gap for w in words)
    a,movement=prediction(C,questions,seed,N)
    b,_=prediction(C,questions,seed,0,True)
    return [dict(log_odds=[x[0],y[0],*x[1:]],zero=z,cells=len(d)*2,degree=d,shape_zero=t)
            for (x,z,d),(y,t,_) in zip(a,b,strict=True)],movement
def accuracy(d):return .5 if abs(d)<=1e-12 else float(d>0)
def logp(d):return min(0,d)-math.log2(1+2**(-abs(d)))
