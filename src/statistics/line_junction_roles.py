"""Factorial comparison of the recorded positions supplying the two sides of a join."""
from collections import Counter, defaultdict
from fractions import Fraction
from statistics import mean
from src.statistics.line_fragment_words import evidence


def pools(view):
    by_page=defaultdict(Counter)
    by_group=defaultdict(set)
    for (g,p,_,_,_),w in view["words"].items():
        by_page[g,p,len(w)][w]+=1
        by_group[g].add(w)
    eligible={k for k,(a,b) in view["seams"].items() if by_page[k[0],k[1],len(a)] and by_page[k[0],k[1],len(b)]}
    return by_page,by_group,eligible


def independent(left,right,lookup,audit):
    # Always return the original occurrence denominator, including equal occurrences.
    if audit:
        numer=sum(n*m for a,n in left.items() for b,m in right.items() if lookup(a,b)[1])
    else:
        tails,heads=Counter(),Counter()
        for a,n in left.items():
            tails[a[-2:]]+=n
        for b,n in right.items():
            heads[b[:2]]+=n
        numer=sum(n*m for a,n in tails.items() for b,m in heads.items() if lookup(a,b)[1])
    return [numer,left.total()*right.total()]


def measures(view,scope,audit):
    bodies,words,eligible=pools(view)
    assert set(scope)<=eligible
    openers=defaultdict(Counter)
    for k in scope:
        b=view["seams"][k][1]
        openers[k[0],k[1],len(b)][b]+=1
    records=defaultdict(list)
    for g in sorted({k[0] for k in scope}):
        stock=set().union(*(s for h,s in words.items() if h!=g))
        lookup=evidence(stock,audit)
        cache={}
        for k in sorted(j for j in scope if j[0]==g):
            _,p,following=k
            a,b=view["seams"][k]
            body_a,body_b=bodies[g,p,len(a)],bodies[g,p,len(b)]
            openings=openers[g,p,len(b)]
            ending=Counter({a:1})
            cell=(p,len(a),len(b))
            if cell not in cache:
                cache[cell]=[independent(body_a,body_b,lookup,audit),independent(body_a,openings,lookup,audit)]
            ii,io=cache[cell]
            ei=independent(ending,body_b,lookup,audit)
            eo=independent(ending,openings,lookup,audit)
            actual=lookup(a,b)[1]
            records[g].append(dict(page=p,following=following,actual=actual,ii=ii,io=io,ei=ei,eo=eo,
                                   mobile=0<eo[0]<eo[1]))
    return describe(records)


def describe(records):
    group_scores={}
    mobile={}
    for g,rows in records.items():
        scores={cell:mean(Fraction(*r[cell]) for r in rows) for cell in ("ii","io","ei","eo")}
        scores["actual"]=mean(Fraction(r["actual"]) for r in rows)
        scores["ending"]=((scores["ii"]-scores["ei"])+(scores["io"]-scores["eo"]))/2
        scores["opening"]=((scores["ii"]-scores["io"])+(scores["ei"]-scores["eo"]))/2
        scores["total"]=scores["ii"]-scores["eo"]
        assert scores["total"]==scores["ending"]+scores["opening"]
        scores["residual"]=scores["actual"]-scores["eo"]
        group_scores[g]={k:float(v) for k,v in scores.items()}
        movable=[r for r in rows if r["mobile"]]
        if movable:
            mobile[g]=[len(movable),float(mean(Fraction(r["actual"])-Fraction(*r["eo"]) for r in movable))]
    def summary(gs):
        return {k:mean(group_scores[g][k] for g in gs) for k in group_scores[gs[0]]} if gs else None
    gs=sorted(group_scores)
    def mobility(m):
        return mean(mobile[g][1] for g in m) if m else None
    return dict(groups=len(gs),n=sum(map(len,records.values())),rates=summary(gs),
                omissions={g:summary([h for h in gs if h!=g]) for g in gs},events=records,
                mobile_groups=len(mobile),mobile=sum(x[0] for x in mobile.values()),mobile_residual=mobility(list(mobile)),
                mobile_omissions={g:mobility([h for h in mobile if h!=g]) for g in mobile})
