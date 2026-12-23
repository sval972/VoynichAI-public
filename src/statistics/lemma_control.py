"""Compare annotated lemma identity at matched shorter-word occurrences."""
from collections import Counter,defaultdict
from io import BytesIO,TextIOWrapper
from math import fsum


def sentences(raw):
    rows=[]
    comments=[]
    with TextIOWrapper(BytesIO(raw),encoding="utf-8",newline=None) as stream:
        for line_no,line in enumerate(stream,1):
            line=line.rstrip("\n")
            if line.startswith("#"):
                comments.append(line)
            elif line:
                fields=line.split("\t")
                if len(fields)!=10:raise ValueError(f"Expected ten columns at source line {line_no}")
                rows.append((line_no,fields))
            elif rows or comments:
                yield comments,rows
                comments,rows=[],[]
        if rows or comments:yield comments,rows


def eligible(rows):
    spans=set()
    for _,fields in rows:
        idx=fields[0]
        if "-" in idx:
            lo,hi=map(int,idx.split("-"))
            assert 0<lo<hi
            spans.update(range(lo,hi+1))
    tokens=[]
    disposition=[]
    for line,fields in rows:
        idx,form,lemma,pos=fields[:4]
        if "-" in idx:reason="multiword_range"
        elif "." in idx:reason="empty_node"
        elif int(idx) in spans:reason="multiword_component"
        elif not form.isalpha():reason="nonalphabetic"
        elif lemma=="_" or pos=="_":reason="missing_annotation"
        else:
            reason="eligible"
            attrs=frozenset(fields[5].split("|")) if fields[5]!="_" else frozenset()
            tokens.append((int(idx),form,lemma,pos,attrs))
        disposition.append([line,idx,reason])
    return tokens,disposition


def insertion(short,long):
    if len(long)!=len(short)+1:return False
    i=0
    while i<len(short) and short[i]==long[i]:i+=1
    return short[i:]==long[i+1:]


def accumulate(tally,short,long,near):
    k=0 if near else 3
    tally[k]+=1
    same=short[2]==long[2]
    tally[k+1]+=int(same)
    tally[k+2]+=int(same and short[3]==long[3] and bool(short[4] and long[4]) and short[4]!=long[4])


def contrast_rows(tokens,audit):
    buckets=defaultdict(lambda:[0]*6)
    if audit:
        # Visit unordered occurrence pairs; assign the shorter anchor after pairing.
        deleting={}
        for j,y in enumerate(tokens):
            for x in tokens[:j]:
                short,long=(x,y) if len(x[1])<len(y[1]) else (y,x)
                if len(long[1])-len(short[1])!=1:continue
                if long[1] not in deleting:
                    w=long[1]
                    deleting[w]={w[:i]+w[i+1:] for i in range(len(w))}
                accumulate(buckets[short[0],long[3]],short,long,short[1] in deleting[long[1]])
    else:
        widths=defaultdict(list)
        for t in tokens:widths[len(t[1])].append(t)
        for short in tokens:
            for long in widths[len(short[1])+1]:
                accumulate(buckets[short[0],long[3]],short,long,insertion(short[1],long[1]))
    return buckets


def analyzed_sentences(raw,audit=False):
    for ordinal,(comments,rows) in enumerate(sentences(raw)):
        sentence_ids=[s[12:] for s in comments if s.startswith("# sent_id = ")]
        assert len(sentence_ids)==1 and rows
        tokens,disposition=eligible(rows)
        by_id={t[0]:t for t in tokens}
        assert len(by_id)==len(tokens)
        counts=contrast_rows(tokens,audit)
        informative=[]
        totals=[0]*6
        for (anchor,pos),values in sorted(counts.items()):
            totals=[a+b for a,b in zip(totals,values)]
            if values[0] and values[3]:
                form=by_id[anchor][1]
                informative.append([anchor,form,pos,*values])
        yield dict(ordinal=ordinal,source_id=sentence_ids[0],block=ordinal//100,
                           dispositions=disposition,strata=informative,all_counts=totals,
                           possible_strata=len(counts))


def analyze(raw,audit=False):
    result=list(analyzed_sentences(raw,audit))
    types={s[1] for r in result for s in r["strata"]}
    source_rows=Counter(d[2] for r in result for d in r["dispositions"])
    assert len(result)>0 and len({r["source_id"] for r in result})==len(result)
    return dict(sentences=result,distinct_informative_anchors=len(types),row_dispositions=dict(source_rows))


def assessment(data,audit=False):
    import numpy as np
    block_rows=defaultdict(list)
    types=set()
    for r in data["sentences"]:
        assert r["block"]==r["ordinal"]//100
        for _,form,pos,n,ns,nf,c,cs,cf in r["strata"]:
            assert 0<=nf<=ns<=n and 0<=cf<=cs<=c and n*c
            types.add(form)
            block_rows[r["block"]].append((ns/n,cs/c))
    assert len(types)==data["distinct_informative_anchors"]
    strata=sum(map(len,block_rows.values()))
    support=dict(strata=strata,blocks=len(block_rows),anchor_forms=len(types))
    if strata<200 or len(block_rows)<15 or len(types)<100:return dict(status="INSUFFICIENT_SUPPORT",support=support)
    summaries={}
    for b,pairs in sorted(block_rows.items()):
        n=len(pairs)
        summaries[b]=[fsum(x for x,y in pairs)/n,fsum(y for x,y in pairs)/n,fsum(x-y for x,y in pairs)/n]
    matrix=np.array(list(summaries.values()))
    blocks=len(matrix)
    indices=np.random.Generator(np.random.PCG64(2245100)).integers(0,blocks,size=(2000,blocks))
    limits={}
    for col,key in enumerate(("near","control","difference")):
        values=matrix[:,col]
        s=fsum(values)
        means=[fsum(values[p])/blocks for p in indices] if audit else values[indices].mean(axis=1)
        deletions=[(s-x)/(blocks-1) for x in values]
        limits[key]=dict(mean=s/blocks,range=list(map(float,np.quantile(means,[.025,.975]))),
                         deletion=[float(min(deletions)),float(max(deletions))])
    interest=limits["difference"]
    lo,hi=interest["range"]
    dl,dh=interest["deletion"]
    g=1e-9
    if min(interest["mean"],dl)>.10+g and lo>g:status="LEMMA_ENRICHMENT"
    elif max(interest["mean"],dh)<-.10-g and hi< -g:status="LEMMA_DEPLETION"
    elif min(lo,dl)>-.10+g and max(hi,dh)<.10-g:status="WITHIN_BAND"
    else:status="OPEN"
    return dict(status=status,support=support,limits=limits,
                near_lower_above_half=limits["near"]["range"][0]>.50+g,block_means=summaries)
