"""Test whether distinct lines on the same face predict a word's page within one leaf."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import re
import numpy as np

DRAWS=1023


def pools(book,split,edges):
    out=defaultdict(lambda:defaultdict(Counter))
    counts=Counter()
    for (g,p,k),words in sorted(book.items()):
        counts["lines"]+=1
        if not re.fullmatch(r"f[0-9]+",g) or set(split[g]["pages"])!={g+"r",g+"v"}:
            continue
        m=re.fullmatch(re.escape(p)+r"\.([0-9]+)",k)
        if not m:continue
        line=int(m.group(1))
        counts["eligible_lines"]+=1
        for i,w in enumerate(words):
            tag=(len(w),i==len(words)-1)
            if edges:tag=(*tag,w[0],w[-1])
            out[g,tag][p[-1],line%2][w]+=1
    return out,counts


def assignment(a,b,x,y,rng,audit,draws):
    ma,mb=a.total(),b.total()
    weights={w:a[w]*mb-b[w]*ma for w in x.keys()|y.keys()}
    levels=sorted(set(weights.values()))
    counts=Counter()
    for w,s in weights.items():counts[s]+=x[w]+y[w]
    less=0
    rank={}
    for s in levels:
        rank[s]=2*less+counts[s]+1
        less+=counts[s]
    nx,ny=x.total(),y.total()
    actual=sum(n*rank[weights[w]] for w,n in x.items())-nx*(nx+1)
    total=nx*ny
    byword=[rank[s] for w,s in sorted(weights.items()) for _ in range(x[w]+y[w])]
    ranks=np.array(byword)
    if len(levels)>1:
        indices=rng.permuted(np.tile(np.arange(len(ranks)),(draws,1)),axis=1)[:,:nx]
        null=ranks[indices].sum(axis=1)-nx*(nx+1)
    else:
        null=np.full(draws,total)
    if audit:
        direct=sum(x[c]*y[d]*(int(weights[c]>weights[d])+int(weights[c]>=weights[d])) for c,d in product(x,y))
        assert actual==direct
        assert Fraction(nx*sum(byword),len(ranks))-nx*(nx+1)==total
    return dict(twice_correct=actual,pairs=total,slots=nx+ny,nonconstant=len(levels)>1,null=null.tolist())


def group_stats(cells):
    n=sum(c["pairs"] for c in cells)
    correct=sum(c["twice_correct"] for c in cells)
    return dict(cells=len(cells),pairs=n,slots=sum(c["slots"] for c in cells),
                informative_slots=sum(c["slots"] for c in cells if c["nonconstant"]),
                twice_correct=correct,null=np.sum([c["null"] for c in cells],axis=0).tolist())


def evaluate(book,split,edges,parity,audit,seed):
    data,counts=pools(book,split,edges)
    groups=defaultdict(list)
    rng=np.random.default_rng(seed)
    for (g,tag),d in sorted(data.items()):
        a,b=(d[s,parity] for s in "rv")
        x,y=(d[s,1-parity] for s in "rv")
        if len(a)<2 or len(b)<2 or not x or not y:continue
        groups[g].append(assignment(a,b,x,y,rng,audit,DRAWS))
    rows={g:group_stats(c) for g,c in groups.items()}
    active=[r for r in rows.values() if r["informative_slots"]]
    total={key:sum(r[key] for r in rows.values()) for key in ("pairs","slots","informative_slots","cells")}
    summary=dict(**total,**counts,groups=len(active),eligible_groups=len(rows),passes=False)
    if active:
        values=np.array([r["twice_correct"]/(2*r["pairs"]) for r in active])
        null=np.mean([np.array(r["null"])/(2*r["pairs"]) for r in active],axis=0)
        mean=float(values.mean())
        low=min([mean,*((values.sum()-values)/(len(values)-1))]) if len(values)>1 else mean
        p=float((1+(null>=mean-1e-12).sum())/(1+len(null)))
        summary.update(accuracy=mean,omit_min=float(low),upper_p=p,
                       passes=bool(len(active)>=8 and total["informative_slots"]>=40 and low>.55 and p<=.025))
    return summary,rows
