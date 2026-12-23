"""Exact capacity of line-private dictionaries with arbitrary length-preserving line order."""
from collections import Counter,defaultdict
from itertools import combinations
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching, maximum_flow
from src.statistics.phrase_code_exceptions import historical, locations, roster


def mask(words):
    return sum(1<<i for i,(a,b) in enumerate(combinations(words,2)) if a==b)


def native(rows,layout):
    return [(n,mask(rows[k]),mask(rows[k])) for k,n in layout]


def sample(stream,start,layout):
    out = []
    pointer = start
    for _,n in layout:
        tokens = stream[pointer+1:pointer+1+n]
        assert len(tokens)==n
        segments = []
        segment = 0
        for i,t in enumerate(tokens):
            if i and (t.sentence!=tokens[i-1].sentence or t.index!=tokens[i-1].index+1):
                segment += 1
            segments.append((segment,t.word))
        out.append((n,mask([t.word for t in tokens]),mask(segments)))
        pointer += n+1
    return out


def accepts(x,y,mode):
    return x==y if mode=="BIJECTIVE" else x & y == x


def capacity(sources,targets,mode,audit):
    """An attaining matching and, on audit, a capacitated pattern-class oracle."""
    if not sources:
        return []
    src=[v for _,v in sources]
    tgt=[v for _,v in targets]
    relation=np.asarray([[accepts(x,y,mode) for y in tgt] for x in src],dtype=np.int8)
    matched=maximum_bipartite_matching(csr_matrix(relation),perm_type='column')
    pairs=[(sources[i][0],targets[int(j)][0]) for i,j in enumerate(matched) if j>=0]
    assert len(set(j for i,j in pairs))==len(pairs)
    if audit:
        left,right=Counter(src),Counter(tgt)
        # Prove optimality independently with integral capacities on whole shape classes.
        size=2+len(left)+len(right)
        net=np.zeros((size,size),dtype=np.int32)
        for i,(x,count) in enumerate(sorted(left.items()),1):
            net[0,i]=count
            for j,y in enumerate(sorted(right),1+len(left)):
                if (x==y if mode=="BIJECTIVE" else (x & ~y)==0):
                    net[i,j]=len(src)
        for j,y in enumerate(sorted(right),1+len(left)):
            net[j,-1]=right[y]
        assert maximum_flow(csr_matrix(net),0,size-1).flow_value==len(pairs)
        for i,j in enumerate(matched):
            assert j<0 or accepts(src[i],tgt[j],mode)
    return pairs


MODES=("BIJECTIVE","MERGE","RESTART_MERGE")


def compare(source,target,audit,save_pairs):
    assert [n for n,_,_ in source]==[n for n,_,_ in target]
    by_length=defaultdict(list)
    for i,(n,_,_) in enumerate(source):
        by_length[n].append(i)
    losses={}
    proof={}
    for mode in MODES:
        pairs=[]
        for ids in by_length.values():
            sx=[(i,source[i][2 if mode=="RESTART_MERGE" else 1]) for i in ids]
            ty=[(i,target[i][1]) for i in ids]
            pairs.extend(capacity(sx,ty,mode,audit))
        losses[mode]=len(source)-len(pairs)
        if save_pairs:
            proof[mode]=sorted(pairs)
    assert losses["RESTART_MERGE"]<=losses["MERGE"]<=losses["BIJECTIVE"]
    return losses,proof


def decisions(targets,controls,n):
    out={}
    for mode in MODES:
        observed=[v[mode] for v in targets]
        reference=[v[mode] for v in controls]
        if not reference:
            out[mode]=dict(status="INSUFFICIENT_WITHIN_SOURCE")
            continue
        strongest=max(reference)
        excess=[x-strongest for x in observed]
        out[mode]=dict(native=observed,control_range=[min(reference),strongest],
                       min_excess=min(excess),above=sum(e>0 for e in excess),
                       material=len(observed)>=8 and min(excess)>.05*n)
    return out
