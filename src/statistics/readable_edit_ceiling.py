"""Finite page/fitting-stock support and conditional source-mixture accounting."""
from collections import Counter
from math import fsum,log2
import numpy as np
from src.statistics.page_edit_support import WordSupportIndex
from tools import E2203_local as local
from tools.E2200_models import AdaptiveRows
from tools.E2198_span import extend_pool

FORMS=("facs","dipl")

def one_edit_or_equal(a,b):
    """Independent exact threshold predicate with at most one skipped position."""
    if abs(len(a)-len(b))>1:
        return False
    if len(a)>len(b):
        a,b=b,a
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b,strict=True))<=1
    i=0
    while i<len(a) and a[i]==b[i]:
        i+=1
    return a[i:]==b[i+1:]

def direct_support(words,queries):
    frequency=Counter(words)
    by_length={}
    for word in sorted(frequency):
        by_length.setdefault(len(word),[]).append(word)
    result={}
    for word in sorted(set(queries)):
        candidates=sorted(v for width in (len(word)-1,len(word),len(word)+1)
            for v in by_length.get(width,()) if v!=word or frequency[word]>1)
        result[word]=next((v for v in candidates if one_edit_or_equal(word,v)),None)
    return result

def eligible_positions(records,stocks,indexes,audit=False):
    candidates=[]
    for ri,row in enumerate(records):
        for wi,pair in enumerate(row["words"][:-1]):
            if all(pair[fi] not in stocks[fi] for fi in range(2)):
                candidates.append((ri,wi,pair))
    support=[]
    for fi in range(2):
        words=[pair[fi] for row in records for pair in row["words"]]
        queries={pair[fi] for _,_,pair in candidates}
        if audit:
            found=direct_support(words+sorted(stocks[fi]),queries)
        else:
            page_index=WordSupportIndex(words)
            found={}
            for word in sorted(queries):
                choices=(page_index.donor(word,True),indexes[fi].donor(word))
                present=[v for v in choices if v is not None]
                found[word]=min(present) if present else None
        support.append(found)
    selected=set()
    coverage=Counter()
    proof=[]
    for ri,wi,pair in candidates:
        donors=[support[fi][pair[fi]] for fi in range(2)]
        status="".join("U" if donor is None else "C" for donor in donors)
        coverage[status]+=1
        proof.append([ri,wi,*donors])
        if status=="UU":
            selected.add((ri,wi))
    return selected,dict(sorted(coverage.items())),proof

def page_scores(records,laws,params,indexes,audit=False,budget=lambda:None):
    stocks=[laws[form][1] for form in FORMS]
    selected,coverage,proof=eligible_positions(records,stocks,indexes,audit)
    learned=[AdaptiveRows(laws[form][0],audit) for form in FORMS]
    onsets=[p["onset"] for p in params]
    persistences=[p["persistence"] for p in params]
    assert len(params)==10
    weights=np.full((2,2,5),-log2(5))
    pools=[[],[]]
    component_totals=np.zeros((2,10))
    full=np.zeros((2,3))
    primary=[]
    for ri,row in enumerate(records):
        texts=[" ".join(pair[fi] for pair in row["words"]) for fi in range(2)]
        paths=[learned[fi].path(texts[fi]) for fi in range(2)]
        increments=[local.components(texts[fi],paths[fi],pools[fi],onsets,persistences,audit) for fi in range(2)]
        component_totals+=np.array([x.sum(axis=1) for x in increments])
        offsets=[0,0]
        for wi,pair in enumerate(row["words"]):
            gains=[]
            for fi,word in enumerate(pair):
                offset=offsets[fi]
                final=wi+1==len(row["words"])
                stop=offset+len(word)+(not final)
                row_head=log2(paths[fi][offset])
                row_tail=fsum(log2(x) for x in paths[fi][offset+1:stop])
                full[fi,0]+=row_head+row_tail
                for panel in range(2):
                    ix=slice(panel*5,(panel+1)*5)
                    head,weights[fi,panel]=local.consume(weights[fi,panel],increments[fi][ix,offset],audit)
                    tail,weights[fi,panel]=local.consume(weights[fi,panel],increments[fi][ix,offset+1:stop].sum(axis=1),audit)
                    gains.append(tail-row_tail)
                    full[fi,panel+1]+=head+tail
                offsets[fi]=stop
            if (ri,wi) in selected:
                entry=[ri,wi,*gains]
                assert np.all(np.isfinite(gains))
                primary.append(entry)
        assert offsets==list(map(len,texts))
        pools=[extend_pool(pools[fi],texts[fi]) for fi in range(2)]
        budget()
    for fi in range(2):
        for panel in range(2):
            exact=local.log_sum(component_totals[fi,panel*5:(panel+1)*5],audit)-log2(5)
            assert abs(exact-full[fi,panel+1])<1e-8
    gains=[fsum(row[j+2] for row in primary) for j in range(4)]
    return dict(primary=primary,n=len(primary),sums=gains,coverage=coverage,support_proof=proof,
        full=full.tolist(),component_totals=component_totals.tolist())
