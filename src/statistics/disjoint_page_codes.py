"""Fit unsegmented transcription counts on nonoverlapping physical line sets by page."""
from collections import Counter,defaultdict
from fractions import Fraction
from hashlib import sha256
from src.statistics import unspaced_count_code as base
import numpy as np


def stable(key):
    return sha256(repr(key).encode()).hexdigest()


def halves(keys,source):
    pages=defaultdict(list)
    for k in keys:
        pages[k[:2]].append(k)
    split={}
    for p,rows in sorted(pages.items()):
        if len(rows)<2:continue
        rows=sorted(rows,key=stable)
        if len(rows)%2:rows.pop()
        rows.sort(key=lambda k:(sum(map(len,source[k])),stable(k)))
        a,b=[],[]
        for x,y in zip(rows[::2],rows[1::2]):
            if int(stable((x,y)),16)%2:x,y=y,x
            a.append(x)
            b.append(y)
        assert len(a)==len(b) and set(a).isdisjoint(b)
        split[p]=(a,b)
    return split


def derange(pages,sizes):
    candidates=[]
    for shift in range(1,len(pages)):
        order=[(i+shift)%len(pages) for i in range(len(pages))]
        if all(pages[i][0]!=pages[j][0] for i,j in enumerate(order)):
            cost=sum(abs(sizes[i]-sizes[j]) for i,j in enumerate(order))
            candidates.append((cost,order))
    if not candidates:raise ValueError("no distinct-group cyclic control")
    return min(candidates)[1]


def rescale(counts,total):
    n=sum(int(v) for v in counts)
    q,r=np.divmod(np.asarray(counts,dtype=np.int64)*total,n)
    order=sorted(range(len(q)),key=lambda j:(-r[j],j))
    q[order[:int(total-q.sum())]]+=1
    assert int(q.sum())==total
    return q


def target_order(letters,lines):
    wanted=defaultdict(set)
    for v in letters.values():wanted[len(v)].add(v)
    choices=defaultdict(Counter)
    for y in lines:
        for n,forms in wanted.items():
            if not n:continue
            for i in range(len(y)-n+1):
                word=y[i:i+n]
                label=base.bag(word)
                if label in forms:choices[label][word]+=1
    return {c:min(choices[val],key=lambda s:(-choices[val][s],s)) if choices[val] else val for c,val in letters.items()}


def fit(target_lines,a,y,xchars,ychars,audit):
    table,loss=base.fit_counts(a,y,audit)
    letters={c:"".join(t*int(n) for t,n in zip(ychars,row)) for c,row in zip(xchars,table)}
    mapping=target_order(letters,target_lines)
    if audit:
        assert all(base.bag(mapping[c])==v for c,v in letters.items())
        check,_,_=base.order_tables([""]*len(target_lines),target_lines,letters,False)
        assert check==mapping
    return dict(mapping=mapping,loss=loss)


def fold(books,folds,view,index,audit):
    source,target=books["FG_FSG"],books[view]
    common=sorted(source.keys() & target.keys())
    split=halves([k for k in common if folds[k[0]]!=index],source)
    pages=sorted(split)
    prepared=[]
    for h in (0,1):
        keys=[k for p in pages for k in split[p][h]]
        lines=["".join(target[k]) for k in keys]
        ys=["".join(w for k in split[p][h] for w in target[k]) for p in pages]
        y,ychars=base.counts(ys)
        sizes=list(map(len,ys))
        order=derange(pages,sizes)
        wrong_y=np.stack([rescale(y[j],sizes[i]) for i,j in enumerate(order)])
        tables={}
        for name,src_half,scores in (("SAME",h,y),("DISJOINT",1-h,y),("WRONG_PAGE",1-h,wrong_y)):
            xs=["".join(w for k in split[p][src_half] for w in source[k]) for p in pages]
            a,xchars=base.counts(xs)
            tables[name]=fit(lines,a,scores,xchars,ychars,audit)
        prepared.append(dict(tables=tables,wrong_indices=order))
    train_x={w for k,ws in source.items() if folds[k[0]]!=index for w in ws}
    train_y={w for k,ws in target.items() if folds[k[0]]!=index for w in ws}
    queries=[(k,i,w,t) for k in common if folds[k[0]]==index and len(source[k])==len(target[k]) for i,(w,t) in enumerate(zip(source[k],target[k])) if w not in train_x and t not in train_y]
    for row in prepared:
        scores=[]
        for k,i,w,t in queries:
            out=dict(key=k,rank=i)
            for name,table in row["tables"].items():
                pred=base.render(w,table["mapping"])
                out[name]=[pred is not None and base.bag(pred)==base.bag(t),pred==t]
            scores.append(out)
        row["scores"]=scores
    return dict(pages=pages,halves=[split[p] for p in pages],directions=prepared)


def summary(rows):
    by_group=defaultdict(Counter)
    for r in rows:
        g=by_group[r["key"][0]]
        g["n"]+=1
        for k in ("SAME","DISJOINT","WRONG_PAGE"):
            g[k]+=r[k][0]
            g[k+"_exact"]+=r[k][1]
    totals={k:sum(r[k] for r in by_group.values()) for k in ("n","SAME","DISJOINT","WRONG_PAGE","SAME_exact","DISJOINT_exact","WRONG_PAGE_exact")}
    means={}
    low={}
    for a,b in (("SAME",None),("DISJOINT",None),("WRONG_PAGE",None),("SAME_exact",None),("DISJOINT_exact",None),
                ("DISJOINT","WRONG_PAGE"),("SAME","DISJOINT")):
        rates=[Fraction(r[a]-(r[b] if b else 0),r["n"]) for r in by_group.values()]
        if not rates:continue
        avg=sum(rates)/len(rates)
        name=a+"-"+b if b else a
        means[name]=float(avg)
        low[name]=min([avg]+[(sum(rates)-v)/(len(rates)-1) for v in rates if len(rates)>1])
    support=totals["n"]>=150 and len(by_group)>=12
    result=dict(**totals,groups=len(by_group),means=means,minimum_omission={k:float(v) for k,v in low.items()})
    result["disjoint_code"]=support and low["DISJOINT"]>Fraction(1,2) and low["DISJOINT-WRONG_PAGE"]>Fraction(1,5)
    result["common_passage_advantage"]=support and low["SAME"]>Fraction(1,2) and low["SAME-DISJOINT"]>Fraction(3,20)
    return result
