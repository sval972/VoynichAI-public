"""Cross-fit geometry and spelling in a two-choice test with a one-word boundary displacement."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import log
from statistics import mean, median
import re
import numpy as np

from src.corpus import ivtff
from src.statistics import fsg_line_fragments as fg
from src.statistics.fsg_dictionary import normalize
from src.statistics.page_turn_repetition import native_edge


def fold(group):
    return int.from_bytes(sha256(("E2346|"+group).encode()).digest()[:4],"big")%5


def inputs(ledger,source,split,audit):
    # The inherited parser enforces checksums, exclusions and literal first-word recovery.
    legal=fg.collect(ledger,split,audit)["seams"]
    books={s:{} for s in ("FSG","ZL","IT")}
    for r in ledger:
        p,loc=r["key"]
        g=r["group"]
        if g in ("f1","f116") or loc=="f111r.14" or r["disposition"]!="ACCEPT":
            continue
        line=next(ivtff.logical_lines(r["raw_source_lines"]))[-1]
        m=ivtff.LOCUS.fullmatch(line)
        tags=ivtff.INLINE.findall(m["text"])
        if m["locator"] not in "@+*" or any(c not in ("$","%") and
                not re.fullmatch(r"@[A-Z]=.",c) for c in tags):
            continue
        ws=normalize(m["text"].strip(),audit)
        assert ws[1:]==r["words"]
        books["FSG"][g,p,int(m["number"])]=(ws,tags)
    from src.statistics.line_fragment_words import collect
    allowed=collect(source,split)
    for r in source:
        g,p,n=r["folio_group"],r["page"],r["locus_number"]
        if g in ("f1","f116") or r["locus_id"]=="f111r.14" or r["locus_type"] not in ("P0","P1"):
            continue
        ws=native_edge(r)["words"]
        if ws and len(ws)>=3:
            books[r["source_id"]][g,p,n]=(ws,r["inline_annotations"])
    legal_by_view={"FSG":legal,**{v:allowed[v]["seams"] for v in ("ZL","IT")}}
    return {v:cases(b,legal_by_view[v]) for v,b in books.items()}


def cases(book,legal):
    pages=defaultdict(dict)
    for (g,p,n),(ws,_) in book.items():
        pages[g,p][n]=sum(map(len,ws))+len(ws)-1
    out={}
    for g,p,n in legal:
        if (g,p,n-1) not in book or (g,p,n) not in book:
            continue
        left=book[g,p,n-1][0]
        right=book[g,p,n][0]
        if min(len(left),len(right))<3:
            continue
        words=left+right
        k=len(left)
        widths=[v for no,v in pages[g,p].items() if no not in (n-1,n)]
        cap=median(widths) if len(widths)>=3 else (sum(map(len,words))+len(words)-2)/2
        def option(i):
            a,b=words[i-1],words[i]
            leftw=sum(map(len,words[:i]))+i-1
            rightw=sum(map(len,words[i:]))+len(words)-i-1
            geom=[abs(leftw-cap)/8,abs(rightw-cap)/8,max(leftw-cap,0)/8,max(rightw-cap,0)/8,
                  max(cap-leftw-len(b),0)/8,abs(leftw-rightw)/8,abs(2*i-len(words))/2,len(a)/4,len(b)/4]
            return (tuple(geom),((min(len(a),8),a[-2:]),(min(len(b),8),b[:2])))
        out[g,p,n]=[option(i) for i in (k,k-1,k+1)]
    return out


def learn_edges(examples):
    counts=defaultdict(Counter)
    for sample in examples:
        for idx,(geom,sides) in enumerate(sample):
            for s,(length,spelling) in enumerate(sides):
                counts[s,length,idx==0][spelling]+=2 if idx==0 else 1
    weights={}
    for s,l,_ in counts.copy():
        yes,no=counts[s,l,True],counts[s,l,False]
        stock=sorted(yes.keys()|no.keys())
        size=(1+len(stock))/2
        for w in stock:
            weights[s,l,w]=log((yes[w]+.5)/(yes.total()+size))-log((no[w]+.5)/(no.total()+size))
    return weights


def design(samples,weights):
    rows=[]
    for sample in samples:
        vectors=[]
        for geo,sides in sample:
            vectors.append([*geo,*[weights.get((s,l,w),0) for s,(l,w) in enumerate(sides)]])
        rows.extend(np.subtract(vectors[0],v) for v in vectors[1:])
    return np.array(rows,dtype=float)


def logistic(x,audit):
    # Pairwise conditional logistic loss, L2 penalty 1, no intercept; dimensions fixed.
    beta=np.zeros(x.shape[1])
    eye=np.eye(len(beta))
    for _ in range(60):
        margin=x@beta
        p=np.exp(-np.logaddexp(0,margin))
        grad=beta-x.T@p
        if np.max(np.abs(grad))<1e-7:
            break
        curvature=p*(1-p)
        hess=eye+(x.T*curvature)@x
        step=np.linalg.lstsq(hess,grad,rcond=None)[0] if audit else np.linalg.solve(hess,grad)
        before=np.logaddexp(0,-margin).sum()+beta@beta/2
        for j in range(32):
            proposed=beta-step/(2**j)
            after=np.logaddexp(0,-x@proposed).sum()+proposed@proposed/2
            if after<=before+1e-12:
                beta=proposed
                break
        else:
            raise ArithmeticError("line search")
    assert np.max(np.abs(beta-x.T@np.exp(-np.logaddexp(0,x@beta))))<1e-6
    return beta


def predict(data,audit):
    ids=sorted(data)
    pools=[[k for k in ids if fold(k[0])==i] for i in range(5)]
    assert all(pools)
    out={}
    for h,held in enumerate(pools):
        slopes=[]
        for offset in (1,3):
            a=pools[(h+offset)%5]+pools[(h+offset+1)%5]
            b=pools[(h+(4-offset))%5]+pools[(h+(5-offset))%5]
            assert not(set(a)&set(b) or set(a)&set(held) or set(b)&set(held))
            weights=learn_edges(data[k] for k in a)
            train=design((data[k] for k in b),weights)
            test=design((data[k] for k in held),weights)
            slopes.append(np.column_stack([test[:,:-2]@logistic(train[:,:-2],audit),test@logistic(train,audit)]))
        margins=(slopes[0]+slopes[1])/2
        for j,k in enumerate(held):
            raw=margins[2*j:2*j+2]
            # Rounding limits platform-dependent near ties and records equivalent audited predictions.
            out[k]=np.round(raw,8).tolist()
    return out


def performance(predictions,keys):
    grouped=defaultdict(list)
    for k in sorted(keys):
        grouped[k[0]].extend(predictions[k])
    groups={}
    for g,obs in grouped.items():
        m=np.array(obs)
        acc=((m>0)+.5*(m==0)).mean(axis=0)
        loss=np.logaddexp(0,-m).mean(axis=0)/log(2)
        groups[g]=[float(acc[0]),float(acc[1]),float(loss[0]),float(loss[1])]
    def summary(gs):
        return [mean(groups[g][i] for g in gs) for i in range(4)] if gs else None
    return dict(n=len(keys),groups=len(groups),rates=summary(groups),per_group=groups,
                omissions={k:summary([g for g in groups if g!=k]) for k in groups})
