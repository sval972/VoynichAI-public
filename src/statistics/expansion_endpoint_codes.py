"""Literal and injective endpoint codes for genuinely aligned historical expansions."""
from collections import Counter,defaultdict
from itertools import combinations
from fractions import Fraction
from src.statistics import abbreviation_near_pairs as distance


def observations(written,expanded,audit):
    out=Counter()
    if audit:
        for i,j in combinations(range(len(written)),2):
            a,b=sorted((written[i],written[j]),key=len)
            if len(a)+1==len(b) and distance.distance_class(a,b,True)==1:
                h=expanded[i] if expanded[i]==expanded[j] else ""
                out[a,b,h]+=1
    else:
        words=defaultdict(Counter)
        for a,h in zip(written,expanded,strict=True):words[a][h]+=1
        for b,bl in words.items():
            for a in {b[:i]+b[i+1:] for i in range(len(b))} & words.keys():
                al=words[a]
                n=sum(al.values())*sum(bl.values())
                for h in al.keys() & bl.keys():
                    out[a,b,h]+=al[h]*bl[h]
                    n-=al[h]*bl[h]
                if n:out[a,b,""]+=n
    return out


def assignment(weights):
    labels=sorted(weights)
    if not labels:return {},dict(cost=0,dual=0)
    codes=sorted({v for d in weights.values() for v in d})
    n=len(labels);m=len(codes)+n
    ceiling=max(v for d in weights.values() for v in d.values())
    cost=[[ceiling-weights[h].get(c,0) for c in codes]+[ceiling]*n for h in labels]
    u=[0]*(n+1);v=[0]*(m+1);p=[0]*(m+1);way=[0]*(m+1)
    for i in range(1,n+1):
        p[0]=i;j=0;used=set();slack=[float("inf")]*(m+1)
        while True:
            used.add(j);active=p[j];step=float("inf");nxt=0
            for t in range(1,m+1):
                if t in used:continue
                reduced=cost[active-1][t-1]-u[active]-v[t]
                if reduced<slack[t]:slack[t]=reduced;way[t]=j
                if slack[t]<step:step=slack[t];nxt=t
            for t in range(m+1):
                if t in used:u[p[t]]+=step;v[t]-=step
                else:slack[t]-=step
            j=nxt
            if p[j]==0:break
        while j:
            t=way[j];p[j]=p[t];j=t
    primal=sum(cost[row-1][t-1] for t,row in enumerate(p[1:],1) if row)
    dual=sum(u[1:])+sum(v[1:])
    assert primal==dual and all(x<=0 for x in v[1:])
    assert all(u[i+1]+v[j+1]<=c for i,row in enumerate(cost) for j,c in enumerate(row))
    mapping={labels[i-1]:codes[t] for t,i in enumerate(p[1:len(codes)+1]) if i and weights[labels[i-1]].get(codes[t],0)}
    assert sum(weights[h][c] for h,c in mapping.items())==ceiling*n-primal
    return mapping,dict(cost=primal,dual=dual,rows=labels,codes=codes,ceiling=ceiling,u=u[1:],v=v[1:])


def fit(events):
    weights=defaultdict(Counter);pairs=defaultdict(Counter)
    for (a,b,h),n in events.items():
        pairs[a,b][h]+=n
        if h:
            weights[h][a]+=n;weights[h][b]+=n
    mapping,proof=assignment(weights)
    literal={h:h for h in weights}
    memory={}
    for e,book in pairs.items():
        h=min(book,key=lambda v:(-book[v],v))
        if h:memory[e]=h
    def hits(d):
        return sum(book.get(d.get(h),0) for h,book in weights.items())
    return literal,mapping,memory,dict(literal=hits(literal),surrogate=hits(mapping),
        relaxed=sum(max(w.values()) for w in weights.values()),true=sum(n for (_,_,h),n in events.items() if h),
        distinct=sum(n for (_,_,h),n in events.items() if not h),labels=len(weights),proof=proof)


def score(events,literal,mapping,memory):
    inverse=[{v:k for k,v in book.items()} for book in (literal,mapping)]
    tally=[[0]*5 for _ in range(3)]
    for (a,b,h),n in events.items():
        answers=[]
        for table in inverse:
            possible={table[w] for w in (a,b) if w in table}
            answers.append(next(iter(possible)) if len(possible)==1 else "")
        answers.append(memory.get((a,b),""))
        for row,ans in zip(tally,answers):
            # correctly named positive, wrong name, missed positive, false name on negative, correct refusal.
            idx=(0 if ans==h else 1 if ans else 2) if h else (3 if ans else 4)
            row[idx]+=n
    return tally


def accuracy(row):
    pos=sum(row[:3]);neg=sum(row[3:])
    return (Fraction(row[0],pos)+Fraction(row[4],neg))/2 if pos and neg else None


def evaluate(pages,folds,checkpoint=lambda *args:None):
    book=sum(pages.values(),Counter())
    literal,mapping,_,full=fit(book)
    deletions={};held={};fits={}
    for fold in sorted(set(folds.values())):
        train=sum((b for p,b in pages.items() if folds[p]!=fold),Counter())
        a,b,m,ref=fit(train)
        fits[str(fold)]={"mapping":b,"proof":ref["proof"],"training_pages":sum(t!=fold for t in folds.values())}
        for p,events in pages.items():
            if folds[p]==fold:held[p]=score(events,a,b,m)
        checkpoint("fold",fold)
    for p,events in pages.items():
        _,_,_,ref=fit(book-events)
        deletions[p]={k:ref[k] for k in ("literal","surrogate","true","distinct")}
    support=full["true"]>=50 and sum(any(h for _,_,h in b) for b in pages.values())>=10
    allcases=[full,*deletions.values()]
    status="SPARSE"
    if support and all(c["true"] for c in allcases):
        if all(10*c["literal"]>=9*c["true"] for c in allcases):status="LITERAL_NINETY"
        elif all(10*c["literal"]<9*c["true"]<=10*c["surrogate"] for c in allcases):status="RELABELING_RESTORES_NINETY"
        elif all(10*c["surrogate"]<9*c["true"] for c in allcases):status="EVEN_RELABELING_BELOW_NINETY"
        else:status="OPEN_OR_INFLUENTIAL"
    contrast={}
    for omit in [None,*pages]:
        totals=[[sum(rows[m][j] for p,rows in held.items() if p!=omit) for j in range(5)] for m in range(3)]
        acc=[accuracy(t) for t in totals]
        contrast[omit or "FULL"]=dict(totals=totals,balanced=[str(v) if v is not None else None for v in acc])
    scores=[c["balanced"] for c in contrast.values()]
    direction="UNASSESSABLE"
    if support and full["distinct"]>=50 and all(all(a is not None for a in r) for r in scores):
        diff=[Fraction(r[1])-Fraction(r[0]) for r in scores]
        direction="GAIN" if min(diff)>Fraction(1,20) else "LOSS" if max(diff)<-Fraction(1,20) else "OPEN"
    return dict(outcome=status,held_surrogate_over_literal=direction,full=full,refitted_omissions=deletions,
                literal=literal,surrogate=mapping,fits=fits,held=held,held_omissions=contrast)
