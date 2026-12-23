"""Predict the allocation of contrasting word endings using neighboring final signs."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from math import log2
from typing import NamedTuple
import numpy as np
from src.statistics.hidden_word_context import one_edit
from src.statistics.lemma_control import sentences,eligible

PANELS = ("ALL","DISJOINT","SAME_LEMMA","LINKED_AGREEMENT","LINKED_DISJOINT","SAME_CASE_NUMBER")
COUNTS = {"Latin":(22775,334407),"Gothic":(3387,34983)}


class Edge(NamedTuple):
    line: str
    left: str
    word: str
    final: bool
    lemma: str
    pos: str
    left_features: tuple
    right_features: tuple
    linked: bool


def grammar(attrs):
    values=[]
    for name in ("Case=","Number="):
        found=[s[len(name):] for s in attrs if s.startswith(name)]
        if len(found)!=1 or "," in found[0]:
            return ()
        values.append(found[0])
    return tuple(values)


def project(raw,name):
    blocks=defaultdict(list)
    seen=set()
    dispositions=Counter()
    counts=Counter()
    for i,(comments,rows) in enumerate(sentences(raw)):
        sid,=[c[12:] for c in comments if c.startswith("# sent_id = ")]
        assert sid not in seen
        seen.add(sid)
        tokens,drops=eligible(rows)
        counts["eligible"]+=len(tokens)
        dispositions.update(d[2] for d in drops)
        heads={int(r[0]):r[6] for _,r in rows if r[0].isdigit()}
        # Keep original ordinals and punctuation/component barriers; remove the first eligible word.
        group=i//100
        output=blocks[group]
        for left,right in zip(tokens[1:],tokens[2:]):
            li,lw,_,_,lf=left
            ri,rw,lemma,pos,rf=right
            if ri!=li+1:
                counts["barrier"]+=1
                continue
            if len(rw)<3 or len(lw)<2 or one_edit(lw,rw):
                counts["short_or_close"]+=1
                continue
            linked=heads[li]==str(ri) or heads[ri]==str(li)
            output.append(Edge(sid,lw,rw,ri==tokens[-1][0],lemma,pos,grammar(lf),grammar(rf),linked))
    if name in COUNTS:
        assert (len(seen),counts["eligible"])==COUNTS[name]
    return blocks,dict(sentences=len(seen),counts=dict(counts),dispositions=dict(dispositions),
                       blocks=len(blocks),edges=sum(map(len,blocks.values())))


def cell(edge):
    return (len(edge.left),len(edge.word),edge.final)


def fitting(blocks,fold):
    tables=defaultdict(Counter)
    by_stem=defaultdict(lambda:defaultdict(Counter))
    for g,edges in blocks.items():
        if g%5==fold:
            continue
        for e in edges:
            c=cell(e)
            xy=e.left[-1],e.word[-1]
            tables[c][xy]+=1
            by_stem[c][e.word[:-1]][xy]+=1
    return tables,by_stem


def model(fit,audit):
    totals,stems=fit
    @lru_cache(maxsize=None)
    def count(c,stem,x,y):
        k=(x,y)
        hist=stems[c]
        value=totals[c][k]-(hist[stem][k] if stem in hist else 0)
        if audit:
            assert value==sum(v[k] for s,v in hist.items() if s!=stem)
        return value
    def probability(c,stem,x,y,a,b):
        direct=(2*count(c,stem,x,a)+1)*(2*count(c,stem,y,b)+1)
        swapped=(2*count(c,stem,x,b)+1)*(2*count(c,stem,y,a)+1)
        return .25+.5*direct/(direct+swapped)
    return probability


def block_result(edges,reader,annotated=True):
    groups=defaultdict(list)
    for e in edges:
        groups[cell(e),e.word[:-1]].append(e)
    panels=PANELS if annotated else PANELS[:2]
    result={s:defaultdict(lambda:np.zeros(4)) for s in panels}
    for (c,stem),events in groups.items():
        for first,second in combinations(events,2):
            x,y=first.left[-1],second.left[-1]
            a,b=first.word[-1],second.word[-1]
            if first.line==second.line or x==y or a==b:
                continue
            if one_edit(first.left,second.word) or one_edit(second.left,first.word):
                continue
            p=reader(c,stem,x,y,a,b)
            val=(1,log2(2*p),1 if p>.5 else 0 if p<.5 else .5,int(p!=.5))
            tags=["ALL"]
            disjoint=not {x,y}.intersection((a,b))
            if disjoint:
                tags.append("DISJOINT")
            if annotated and first.lemma==second.lemma and first.pos==second.pos:
                tags.append("SAME_LEMMA")
                f,h=first.right_features,second.right_features
                if f and h and f==h:
                    tags.append("SAME_CASE_NUMBER")
                if (f and h and f!=h and first.left_features==f and second.left_features==h
                    and first.linked and second.linked):
                    tags.append("LINKED_AGREEMENT")
                    if disjoint:
                        tags.append("LINKED_DISJOINT")
            for tag in tags:
                result[tag][stem]+=val
    return {k:{s:np.round(a,10).tolist() for s,a in sorted(v.items())} for k,v in result.items()}


def summary(blocks,panels,seed):
    out={}
    for j,tag in enumerate(panels):
        rows={g:r[tag] for g,r in blocks.items() if r[tag]}
        if len(rows)<2:
            out[tag]=dict(status="INSUFFICIENT_SUPPORT",groups=len(rows))
            continue
        # Occurrence-pair weighted within block, equal weight across contributing blocks.
        gs=list(rows)
        vec=np.array([np.sum(list(rows[g].values()),axis=0) for g in gs])
        values=vec[:,1:3]/vec[:,:1]
        n=len(values)
        means=values.mean(axis=0)
        omitted=[means,*((values.sum(axis=0)-values)/(n-1))]
        changes=defaultdict(list)
        for i,g in enumerate(gs):
            for stem,v in rows[g].items():
                changes[stem].append((i,v))
        for members in changes.values():
            ii=np.array([i for i,_ in members])
            left=vec[ii]-np.array([v for _,v in members])
            keep=left[:,0]>0
            denominator=n-int((~keep).sum())
            if denominator:
                omitted.append((values.sum(axis=0)-values[ii].sum(axis=0)+(left[keep,1:3]/left[keep,:1]).sum(axis=0))/denominator)
        low=np.min(omitted,axis=0)
        high=np.max(omitted,axis=0)
        boot=np.random.default_rng(seed+j).integers(n,size=(2000,n))
        ci=np.quantile(values[boot].mean(axis=1),[.025,.975],axis=0)
        sufficient=n>=8 and len(changes)>=12 and vec[:,0].sum()>=100 and vec[:,3].sum()>=60
        status="INSUFFICIENT_SUPPORT" if not sufficient else "ENDING_ASSIGNMENT_RECOVERED" if low[0]>.02 and low[1]>.55 and ci[0,0]>0 and ci[0,1]>.5 else "UNRESOLVED"
        out[tag]=dict(status=status,groups=n,stems=len(changes),pairs=int(vec[:,0].sum()),nonties=int(vec[:,3].sum()),
                      means=means.tolist(),omission_low=low.tolist(),omission_high=high.tolist(),interval=ci.tolist())
    return out
