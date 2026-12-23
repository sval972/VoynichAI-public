"""Finite whole-line choices with variable window denominators."""
from collections import deque
from math import fsum
from typing import NamedTuple

ROLES = ("SECOND","INTERIOR","PENULTIMATE","LAST")
PANELS = ("ALL","WITHIN_LINE")
FEATURES = ("windows","returns","exact_hits","distinct_hits","exact_score","distinct_score")
NFEAT = len(FEATURES)
WIDTH = len(PANELS)*NFEAT
RATIO_PAD = 1e-10
RATIO_STEPS = 39
MAX_STATES = 2048
MAX_EDGES = 100000


class Edge(NamedTuple):
    start: int
    end: int
    option: int
    features: tuple


def tail_roles(words):
    """Use the standard noninitial role on this exact option's full word list."""
    cells=[[] for _ in ROLES]
    for i,word in enumerate(words[1:],1):
        if i==len(words)-1:
            k=3
        elif i==len(words)-2:
            k=2
        elif i==1:
            k=0
        else:
            k=1
        cells[k].append(word)
    return tuple(tuple(x) for x in cells)


def advance(state, option, score, audit):
    next_state=[]
    terms=[[] for _ in range(WIDTH)]
    for role,past,words in zip(ROLES,state,option,strict=True):
        if not words:
            next_state.append(past)
            continue
        if audit:
            joined=(*past,*words)
            triples=zip(joined,joined[1:],joined[2:])
            examples=((i+2-len(past),triple) for i,triple in enumerate(triples))
            next_state.append(joined[-2:])
        else:
            tape=deque(past,maxlen=3)
            examples=[]
            for i,w in enumerate(words):
                tape.append(w)
                if len(tape)==3:
                    examples.append((i,tuple(tape)))
            next_state.append(tuple(tape)[-2:])
        for pos,triple in examples:
            result=score(*triple,role)
            assert len(result)==NFEAT and result[0]==1
            indices=(0,NFEAT) if pos>=2 else (0,)
            for offset in indices:
                for i,value in enumerate(result):
                    terms[offset+i].append(value)
    values=[]
    for i,seq in enumerate(terms):
        values.append(sum(seq) if i%NFEAT<4 else fsum(seq))
    return tuple(next_state),tuple(values)


def compile_lines(lines, score, audit, budget):
    """The suffix state records only the last two words on each original role tape."""
    states=[tuple(() for _ in ROLES)]
    levels=[]
    total_edges=0
    max_states=1
    for options in lines:
        assert 1<=len(options)<=2
        formatted=tuple(tail_roles(o) for o in options)
        raw=[]
        for i,prior in enumerate(states):
            for k,option in enumerate(formatted):
                future,m=advance(prior,option,score,audit)
                raw.append((i,future,k,m))
            budget()
        future=sorted({edge[1] for edge in raw})
        by_state={f:i for i,f in enumerate(future)}
        states=future
        total_edges+=len(raw)
        max_states=max(max_states,len(states))
        assert len(states)<=MAX_STATES and total_edges<=MAX_EDGES
        levels.append([Edge(i,by_state[f],k,m) for i,f,k,m in raw])
    assert levels
    return levels,max_states,total_edges


def scalar_bound(graph, value, choose_min, audit):
    op=min if choose_min else max
    if not audit:
        prev={0:0}
        for edges in graph:
            current={}
            for e in edges:
                cand=prev[e.start]+value(e.features)
                if e.end in current:
                    cand=op(cand,current[e.end])
                current[e.end]=cand
            prev=current
        return op(prev.values())
    prev={e.end:0 for e in graph[-1]}
    for edges in reversed(graph):
        current={}
        for e in edges:
            cand=prev[e.end]+value(e.features)
            if e.start in current:
                cand=op(cand,current[e.start])
            current[e.start]=cand
        prev=current
    assert set(prev)=={0}
    return prev[0]


def corner(graph, take_split):
    state=0
    terms=[]
    for edges in graph:
        selected=[e for e in edges if e.start==state]
        assert len(selected) in (1,2)
        edge=selected[-1] if take_split else selected[0]
        terms.append(edge.features)
        state=edge.end
    return [sum(r[i] for r in terms) if i%NFEAT<4 else fsum(r[i] for r in terms)
            for i in range(WIDTH)]


def group_bounds(graphs,audit,budget):
    """Compute exact integer extrema and enclosed extrema of score/windows."""
    levels={}
    corners=[list(zip(*(corner(g,flag) for g in graphs),strict=True)) for flag in (False,True)]
    for pi,panel in enumerate(PANELS):
        offset=pi*NFEAT
        lower=[]
        upper=[]
        for k in range(NFEAT):
            lo=[scalar_bound(g,lambda x:x[offset+k],True,audit) for g in graphs]
            hi=[scalar_bound(g,lambda x:x[offset+k],False,audit) for g in graphs]
            aggregate=sum if k<4 else fsum
            lower.append(aggregate(lo))
            upper.append(aggregate(hi))
            budget()
        rates={}
        for event,k in (("EXACT",4),("DISTINCT",5)):
            if not lower[0]:
                rates[event]=None
                continue
            if upper[0]==lower[0]:
                rates[event]=[[v[k]/lower[0]]*2 for v in (lower,upper)]
                continue
            spans=[]
            for choose_min in (True,False):
                left,right=-1.,1.
                for _ in range(RATIO_STEPS):
                    t=(left+right)/2
                    result=fsum(scalar_bound(g,lambda x:x[offset+k]-t*x[offset],
                                             choose_min,audit) for g in graphs)
                    if result>=0.:
                        left=t
                    else:
                        right=t
                    budget()
                spans.append([max(-1.,left-RATIO_PAD),min(1.,right+RATIO_PAD)])
            rates[event]=spans
        summaries={}
        for label,material in zip(("JOIN","SPLIT"),corners,strict=True):
            col=material[offset:offset+NFEAT]
            values=[sum(seq) if i<4 else fsum(seq) for i,seq in enumerate(col)]
            assert all(l-1e-10<=x<=u+1e-10 for l,x,u in zip(lower,values,upper,strict=True))
            summaries[label]=values
        levels[panel]=dict(min_additive=lower,max_additive=upper,ratio=rates,corners=summaries)
    return levels
