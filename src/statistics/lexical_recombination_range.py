"""Certify attainable and unavoidable word reuse for prescribed, layered sign pairs."""
from collections import Counter, defaultdict
from itertools import pairwise
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp
from scipy.sparse import csc_matrix
from src.statistics.within_word_pair_recombination import margins, observations, external_vocabulary

SCALE=1000000
LIMIT=2500


def routes(words, backwards=False, limit=LIMIT):
    rows=[w[::-1] for w in words] if backwards else words
    edges=margins(rows)
    partial=sorted({w[0] for w in rows})
    for layer in edges:
        following=defaultdict(list)
        for a,b in layer:
            following[a].append(b)
        after=[]
        for path in partial:
            after.extend(path+b for b in following[path[-1]])
            if len(after)>limit:
                return None
        partial=after
    return sorted(w[::-1] if backwards else w for w in partial)


def design(words, paths):
    edges=margins(words)
    labels=[(i,a,b) for i,c in enumerate(edges) for a,b in sorted(c)]
    idx={k:i for i,k in enumerate(labels)}
    cols=[[idx[i,a,b] for i,(a,b) in enumerate(pairwise(w))] for w in paths]
    demands=[edges[i][a,b] for i,a,b in labels]
    return cols,demands


def certified(cols, demands, costs, dual, n):
    penalty=max([0,*[sum(dual[i] for i in col)-SCALE*c for col,c in zip(cols,costs)]])
    value=sum(b*y for b,y in zip(demands,dual))-n*penalty
    return max(0,-(-value//SCALE))


def verify(words,paths,cols,b,costs,proof):
    counts=Counter(dict(proof["assignment"]))
    assert all(w in paths and isinstance(n,int) and n>0 for w,n in counts.items())
    assert sum(counts.values())==len(words)
    realized=[w for w,n in counts.items() for _ in range(n)]
    assert margins(realized)==margins(words)
    value=sum(c*counts[w] for w,c in zip(paths,costs))
    dual=proof["dual"]
    assert len(dual)==len(b) and all(isinstance(i,int) for i in dual)
    lower=certified(cols,b,costs,dual,len(words))
    assert lower<=value and [lower,value]==proof["bounds"]
    return lower,value


def solve(words,paths,cols,b,cost):
    counts=Counter(words)
    n=len(words)
    c=np.array(cost,dtype=int)
    rows=[i for col in cols for i in col]
    owners=[j for j,col in enumerate(cols) for _ in col]
    a=csc_matrix((np.ones(len(rows)),(rows,owners)),shape=(len(b),len(c)))
    threshold=[counts[w] for w in paths]
    dual=[0]*len(b)
    if len(set(cost))==1:
        # Every legal path pays the same cost. Price it once at the first edge.
        for col in cols:dual[col[0]]=SCALE*cost[0]
    else:
        relaxation=linprog(c,A_eq=a,b_eq=b,bounds=(0,None),method="highs",options={"time_limit":2.})
        if relaxation.success:
            dual=[int(round(y*SCALE)) for y in relaxation.eqlin.marginals]
        def maybe_update(solution):
            nonlocal threshold
            if solution is None:return
            x=np.rint(solution).astype(int)
            if min(x)>=0 and np.array_equal(a@x,np.array(b)) and c@x<c@threshold:
                threshold=x.tolist()
        maybe_update(relaxation.x)
        if certified(cols,b,cost,dual,n)<c@threshold:
            integer=milp(c,integrality=np.ones(len(c)),bounds=Bounds(0,np.inf),
                         constraints=LinearConstraint(a,b,b),options={"time_limit":2.,"mip_rel_gap":0.})
            maybe_update(integer.x)
    value=int(c@threshold)
    proof=dict(assignment=[[w,x] for w,x in zip(paths,threshold) if x],dual=dual,
               bounds=[certified(cols,b,cost,dual,n),value])
    verify(words,paths,cols,b,cost,proof)
    return proof


def cell(words,known,prior=None):
    n=len(words)
    observed=sum(w in known for w in words)
    paths=routes(words,backwards=prior is not None)
    if paths is None:
        # The route cap is independent of direction since all prefixes extend to a full path.
        out=dict(censored=True,n=n,observed=observed,
                 minimum=[0,observed],maximum=[observed,n])
        if prior is not None: assert prior==out
        return out
    cols,b=design(words,paths)
    cost=[int(w in known) for w in paths]
    complement=[1-h for h in cost]
    if prior is None:
        small=solve(words,paths,cols,b,cost)
        large=solve(words,paths,cols,b,complement)
    else:
        small,large=prior["small"],prior["large"]
        verify(words,paths,cols,b,cost,small)
        verify(words,paths,cols,b,complement,large)
    lo,hi=large["bounds"]
    out=dict(censored=False,n=n,observed=observed,paths=len(paths),small=small,large=large,
             minimum=small["bounds"],maximum=[n-hi,n-lo])
    if prior is not None:assert prior==out
    return out


def group(cells,lexicon,prior):
    render={c[0]:c for w in cells for c in w}
    strata=defaultdict(list)
    for w in cells:
        strata[tuple(tuple(map(len,c)) for c in w)].append("".join(c[0] for c in w))
    known={w for w,z,t in lexicon if all(c in render for c in w)
           and "".join(render[c][1] for c in w)==z and "".join(render[c][2] for c in w)==t}
    results=[]
    for i,(shape,words) in enumerate(sorted(strata.items())):
        proof=cell(words,known,None if prior is None else prior[i]["proof"])
        results.append(dict(shape=shape,proof=proof))
    return results


def assess(groups):
    cells=[r["proof"] for rows in groups.values() for r in rows]
    total=lambda records,key,i:sum(r[key][i] for r in records)
    observed=sum(c["observed"] for c in cells)
    ng=sum(total([r["proof"] for r in rows],"minimum",1)<total([r["proof"] for r in rows],"maximum",0)
           for rows in groups.values())
    return dict(words=sum(c["n"] for c in cells),observed=observed,groups=len(groups),variable_groups=ng,
                strata=len(cells),censored=sum(c["censored"] for c in cells),
                minimum=[total(cells,"minimum",i) for i in (0,1)],maximum=[total(cells,"maximum",i) for i in (0,1)])
