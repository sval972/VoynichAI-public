"""Recover documented reference identity using language-private anchor overlaps."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import re
import numpy as np

LANGS=("Arabic","Latin")


def complete(books):
    keep={}
    for book,data in books.items():
        bylang={}
        rejected=set()
        for lang,rows in data.items():
            chapters=defaultdict(dict)
            for k,words in rows.items():
                match=re.fullmatch(re.escape(book)+r"\.([1-9][0-9]*)\.([1-9][0-9]*)",k)
                if match:
                    ch,j=map(int,match.groups())
                    assert j not in chapters[ch]
                    chapters[ch][j]=(k,words)
                else:
                    prefix=re.match(re.escape(book)+r"\.([1-9][0-9]*)\.",k)
                    assert prefix, k
                    rejected.add(int(prefix[1]))
            bylang[lang]=chapters
        valid={}
        for ch in sorted(set.intersection(*(set(v) for v in bylang.values()))):
            left,right=(bylang[lang][ch] for lang in LANGS)
            if ch not in rejected and set(left)==set(right)==set(range(1,max(left)+1)):
                for j in sorted(left):
                    k=left[j][0]
                    if left[j][1] and right[j][1]:
                        valid[k]=(ch,{l:bylang[l][ch][j][1] for l in LANGS})
        keep[book]=valid
    return keep


def vectors(anchors, queries):
    df=Counter(w for words in anchors for w in set(words))
    weights={w:2*len(anchors)//(1+c) for w,c in df.items()}
    sets=[set(a) for a in anchors]
    def vector(words):
        query=set(words)
        return [sum(weights[w] for w in query & a) for a in sets]
    return np.array([vector(q) for q in queries],dtype=np.int64)


def evaluate(anchorbook, testbook, target, n, audit, seed, draws=255):
    source=next(l for l in LANGS if l!=target)
    keys=sorted(anchorbook,key=lambda k:(sha256(k.encode()).digest(),k))[:n]
    assert len(keys)==n and n%4==0
    q=sorted(testbook)
    anchors={l:[anchorbook[k][1][l] for k in keys] for l in LANGS}
    vs={l:vectors(anchors[l],[testbook[k][1][l] for k in q]) for l in LANGS}
    bins=defaultdict(list)
    for i,k in enumerate(q):
        ch,forms=testbook[k]
        bins[ch,len(forms[target])].append(i)
    pairs=[(ch,i,j) for (ch,_),ix in sorted(bins.items()) for i,j in combinations(ix,2)]
    if not pairs:
        return dict(pairs=0,chapters=0,passes=False),{}
    chapters,i,j=np.array(pairs).T
    a=vs[source][i]-vs[source][j]
    b=vs[target][i]-vs[target][j]
    limit=n*n*int(abs(a).max())*int(abs(b).max())*2
    assert limit < 2**62
    adjustment=a.sum(axis=1)*b.sum(axis=1)
    def scores(permutation):
        return n*(a*b[:,permutation]).sum(axis=1)-adjustment
    original=np.arange(n)
    true=scores(original)
    if audit:
        for u,(left,right) in enumerate(zip(a.tolist(),b.tolist())):
            independent=sum(x*(n*y-sum(right)) for x,y in zip(left,right))
            assert independent==true[u]
    ch,idx,counts=np.unique(chapters,return_inverse=True,return_counts=True)
    def aggregate(values):
        return np.bincount(idx,weights=(1+np.sign(values)),minlength=len(ch))/(2*counts)
    obs=aggregate(true)
    rng=np.random.default_rng(seed)
    blocks=np.array(sorted(range(n),key=lambda h:(len(anchors[target][h]),h))).reshape(-1,4)
    null=[]
    for _ in range(draws):
        perm=original.copy()
        perm[blocks]=rng.permuted(blocks,axis=1)
        null.append(float(aggregate(scores(perm)).mean()))
    mean=float(obs.mean())
    low=min(mean,float(((obs.sum()-obs)/(len(ch)-1)).min())) if len(ch)>1 else mean
    nullmean=float(np.mean(null))
    p=(1+sum(v>=mean-1e-12 for v in null))/(draws+1)
    summary=dict(pairs=len(pairs),chapters=len(ch),ties=int((true==0).sum()),accuracy=mean,
                 omission_min=low,null_mean=nullmean,gain=mean-nullmean,upper_p=p,
                 passes=bool(len(ch)>=12 and len(pairs)>=100 and low>.60 and mean-nullmean>.05 and p<=.025))
    detail=dict(anchors=keys,chapters=[(int(c),int(k),float(v)) for c,k,v in zip(ch,counts,obs)],null=null)
    return summary,detail
