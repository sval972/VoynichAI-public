"""Exact three-word collision floors under first-order, end-position-specific word counts."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import numpy as np
from src.statistics.whole_line_recurrence import retained

DRAWS=999


def pools(rows):
    result=defaultdict(list)
    for (g,p,k),words in sorted(rows.items()):
        for pos in range(len(words)-1):
            prev=words[pos-1] if pos else ""
            result[g,len(words)-1-pos,words[pos]].append((prev,words[pos+1]))
    return result


def eligible(a,b,c):
    return bool(a) and a!=b and b!=c and a!=c


def tables(parts):
    by_group=defaultdict(dict)
    for (g,depth,b),edges in parts.items():
        lhs=Counter(a for a,c in edges)
        rhs=Counter(c for a,c in edges)
        joint=Counter(edges)
        n=len(edges)
        for a,x in lhs.items():
            for c,y in rhs.items():
                if not eligible(a,b,c):
                    continue
                key=(a,b,c)
                data=by_group[g].setdefault(key,[0,0,Fraction(),0])
                data[0]+=joint[a,c]
                data[1]+=max(0,x+y-n)
                data[2]+=Fraction(x*y,n)
                data[3]+=min(x,y)
    return by_group


def pair_summary(by_group):
    counts=Counter(t for rows in by_group.values() for t in rows)
    active=sorted(t for t,n in counts.items() if n>=2)
    keys=set(active)
    recurrent=Counter()
    pairs=[]
    for g,h in combinations(sorted(by_group),2):
        a,b=by_group[g],by_group[h]
        obs=floor=0
        exp=Fraction()
        for t in a.keys()&b.keys()&keys:
            x,y=a[t],b[t]
            obs+=x[0]*y[0]
            floor+=x[1]*y[1]
            exp+=x[2]*y[2]
            if x[0] and y[0]:
                recurrent[t]+=x[0]*y[0]
        pairs.append((g,h,obs,floor,exp))
    return active,recurrent,pairs


def simulated(parts,groups,active,audit,seed,draws):
    loc={key:i for i,key in enumerate(active)}
    missing=len(active)
    previous=np.zeros((draws,missing+1),dtype=np.int64)
    collisions=np.zeros(draws,dtype=np.int64)
    rng=np.random.default_rng(seed)
    for g in groups:
        simulated_counts=np.zeros_like(previous)
        for (group,depth,b),edges in sorted(parts.items()):
            if group!=g:
                continue
            ls,rs=zip(*edges)
            left,ii=np.unique(ls,return_inverse=True)
            right,jj=np.unique(rs,return_inverse=True)
            grid=np.array([[loc.get((a,b,c),missing) for c in right] for a in left])
            if np.all(grid==missing):
                continue
            if min(len(left),len(right))==1:
                fixed=np.bincount(grid[ii,jj],minlength=missing+1)
                simulated_counts+=fixed
                continue
            order=rng.permuted(np.tile(np.arange(len(edges)),(draws,1)),axis=1)
            shuffled=jj[order]
            if audit:
                for i,j in zip(*np.nonzero(grid!=missing)):
                    simulated_counts[:,grid[i,j]]+=(shuffled[:,ii==i]==j).sum(axis=1)
            else:
                ids=grid[ii,shuffled]
                np.add.at(simulated_counts,(np.arange(draws)[:,None],ids),1)
        simulated_counts[:,missing]=0
        collisions+=(simulated_counts*previous).sum(axis=1)
        previous+=simulated_counts
    return collisions


def evaluate(rows,seed,audit,draws=DRAWS):
    parts=pools(rows)
    by_group=tables(parts)
    active,recurrent,pairs=pair_summary(by_group)
    groups=sorted(by_group)
    arr=simulated(parts,groups,active,audit,seed,draws)
    def totals(sub):
        return [sum(p[j] for p in sub) for j in (2,3,4)]
    obs,floor,exp=totals(pairs)
    assert floor<=obs and np.all(arr>=floor)
    omit=[totals([p for p in pairs if g not in p[:2]]) for g in groups]
    all_stats=[[obs,floor,exp],*omit]
    forced=min((f/o if o else 0.) for o,f,e in all_stats)
    relative=min((float((o-e)/e) if e else 0.) for o,f,e in all_stats)
    tail=(1+int((arr>=obs).sum()))/(draws+1)
    contributing={g for p in pairs if p[2]>0 for g in p[:2]}
    supported=len(contributing)>=10 and len(recurrent)>=12
    if not supported:
        status="INSUFFICIENT_RECURRENT_TYPES"
    elif forced>=.9:
        status="NINETY_PERCENT_FORCED"
    elif relative>.20 and obs-exp>=10 and arr.max()-arr.min()>=4 and tail<=.025:
        status="ADDITIONAL_PHRASE_RECURRENCE"
    else:
        status="UNRESOLVED"
    summary=dict(status=status,groups=len(groups),contributing_groups=len(contributing),lines=len(rows),candidate_types=len(active),recurrent_types=len(recurrent),
                 observed=obs,floor=floor,expected=str(exp),expected_decimal=float(exp),floor_share=floor/obs if obs else None,
                 minimum_floor_share=forced,minimum_relative_excess=relative,null_interval=np.quantile(arr,[.025,.975]).tolist(),
                 null_mean=float(arr.mean()),tail=tail)
    evidence=dict(types=[[t,{g:[x[0],x[1],str(x[2]),x[3]] for g,vs in by_group.items() if (x:=vs.get(t)) is not None}] for t in active],
                  group_pairs=[[g,h,o,f,str(e)] for g,h,o,f,e in pairs],null=arr.tolist(),lines=sorted(rows))
    return summary,evidence


def common_lines(books):
    return {k for k in set.intersection(*(set(rows) for rows in books.values()))
            if all(retained(rows[k],"".join(rows[k])) for rows in books.values())}
