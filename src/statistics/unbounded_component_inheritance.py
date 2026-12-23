"""Width-free one-component change envelopes across paired documentary readings."""
from collections import defaultdict
from fractions import Fraction
from math import lcm
import re
from src.statistics.expansion_endpoint_codes import assignment


def shared(x,y,audit):
    p=next((i for i,(a,b) in enumerate(zip(x,y)) if a!=b),min(len(x),len(y)))
    s=next((i for i,(a,b) in enumerate(zip(reversed(x),reversed(y))) if a!=b),min(len(x),len(y)))
    n=min(len(x),len(y),p+s)
    if audit:
        actual=max(i+j for i in range(min(len(x),len(y))+1) if x[:i]==y[:i]
                   for j in range(min(len(x),len(y))-i+1) if j==0 or x[-j:]==y[-j:])
        assert n==actual
    return n


def order(rows):
    dp=[0]*(len(rows[0])+1)
    for row in rows:
        previous=dp
        dp=[0]
        for j,v in enumerate(row):
            dp.append(max(dp[-1],previous[j+1],previous[j]+v))
    return dp[-1]


def capacities(rows,audit):
    best=order(rows)
    if audit:assert best==order([r[::-1] for r in rows[::-1]])
    w={i:dict(enumerate(row)) for i,row in enumerate(rows)}
    assigned,cert=assignment(w)
    maximum=sum(w[i][j] for i,j in assigned.items())
    assert maximum>=best and cert["dual"]==cert["cost"]
    return best,maximum


def pair(earlier,later,audit):
    views=tuple(earlier)
    m,n=len(earlier[views[0]]),len(later[views[0]])
    scale=lcm(*(len(y) for v in views for y in later[v]))
    result={}
    union={}
    for v in views:
        ind=[[1]*n]
        rep=[[scale]*n]
        for x in earlier[v]:
            a,b=[],[]
            for y in later[v]:
                r=shared(x,y,audit)
                a.append(int(r==min(len(x),len(y))))
                b.append(r*(scale//len(y)))
            ind.append(a)
            rep.append(b)
        for name,rows in (("IND",ind),("REP",rep)):
            result[v+"_"+name]=capacities(rows,audit)
            if name not in union:union[name]=rows
            else:union[name]=[[max(x,y) for x,y in zip(a,b)] for a,b in zip(union[name],rows)]
        assert len(ind)==m+1
    for name,rows in union.items():
        result["UNION_"+name]=capacities(rows,audit)
    return dict(scale=scale,targets=n,bounds=result)


def evaluate(books,views,audit):
    keys=set.intersection(*(set(books[v]) for v in views))
    pages=defaultdict(dict)
    mismatched=0
    for k in sorted(keys):
        g,p,line=k
        match=re.fullmatch(re.escape(p)+r"\.([0-9]+)",line)
        if not match:continue
        ws={v:books[v][k] for v in views}
        sizes={len(w) for w in ws.values()}
        if len(sizes)>1:
            mismatched+=1
            continue
        if min(sizes)<4:continue
        idx=int(match[1])
        assert idx not in pages[g,p]
        pages[g,p][idx]=ws
    evidence=defaultdict(list)
    for (g,p),lines in sorted(pages.items()):
        for idx,earlier in sorted(lines.items()):
            if idx%2 and idx+1 in lines:
                row=pair(earlier,lines[idx+1],audit)
                row.update(page=p,donor_number=idx)
                evidence[g].append(row)
    n=sum(r["targets"] for rows in evidence.values() for r in rows)
    good=len(evidence)>=12 and n>=150
    stats=dict(groups=len(evidence),targets=n,pairs=sum(map(len,evidence.values())),mismatched_lines=mismatched,
               support=good,methods={})
    if not evidence:return stats,evidence
    first=next(iter(evidence.values()))[0]
    for key in first["bounds"]:
        for col,name in enumerate(("ordered","free")):
            group=[]
            pooled=Fraction()
            for g,rows in evidence.items():
                total=sum(Fraction(r["bounds"][key][col],r["scale"] if key.endswith("REP") else 1) for r in rows)
                group.append(total/sum(r["targets"] for r in rows))
                pooled+=total
            avg=sum(group)/len(group)
            omission=[avg]
            if len(group)>1:omission +=[(sum(group)-v)/(len(group)-1) for v in group]
            stats["methods"][key+"_"+name]=dict(mean=float(avg),low=float(min(omission)),high=float(max(omission)),
                total=str(pooled),majority="INSUFFICIENT" if not good else "EXCLUDED" if max(omission)<Fraction(1,2)
                else "PERMITTED" if min(omission)>=Fraction(1,2) else "MIXED")
    return stats,evidence
