"""Closed-reader diagnostics, never a decoder or confidence measure."""
from fractions import Fraction
from tools.E386_sequence_graph import validate_graph

def reachability(n, edges, target):
    es=validate_graph(n,edges,0)
    if not isinstance(target,list) or any(not isinstance(k,str) or not k for k in target):raise ValueError('Literal target list required')
    reachable={0};reverse={n};states={(0,0)}
    for a,b,label in es:
        if a in reachable:reachable.add(b)
        for j in range(len(target)+1):
            if (a,j) in states:
                if label is None:states.add((b,j))
                elif j<len(target) and label==target[j]:states.add((b,j+1))
    for a,b,label in reversed(es):
        if b in reverse:reverse.add(a)
    outgoing={a for a,b,k in es}
    return dict(reachable_nodes=sorted(reachable),reverse_reachable_nodes=sorted(reverse),greatest_reachable_column=max(reachable),reachable_dead_ends=sorted(x for x in reachable if x!=n and x not in outgoing),target_states=[list(s) for s in sorted(states)],complete_target_state_reachable=(n,len(target)) in states)

def score_extrema(patterns,intervals,labels,target):
    byid={p['id']:p for p in patterns}
    if len(byid)!=len(patterns):raise ValueError('Unique pattern IDs required')
    for p in patterns:
        if set(p['scores'])!=set(labels):raise ValueError('Exact supplied key required')
    spanmap={p:[] for p in byid}
    for a,b,p in intervals:
        if p not in spanmap:raise ValueError('Bound pattern ID required')
        spanmap[p].append([a,b,p])
    out={}
    for label in labels:
        maximum=None;maxids=[];maxmargin=None;marginids=[];accepted=[]
        for p in patterns:
            score=Fraction(*p['scores'][label])
            if maximum is None or score>maximum:maximum=score;maxids=[p['id']]
            elif score==maximum:maxids.append(p['id'])
            if p['decision']['accepted_label']==label:accepted.extend(spanmap[p['id']])
            if label in target:
                other=max(Fraction(*v) for k,v in p['scores'].items() if k!=label);margin=score-other
                if maxmargin is None or margin>maxmargin:maxmargin=margin;marginids=[p['id']]
                elif margin==maxmargin:marginids.append(p['id'])
        pair=lambda x:None if x is None else [x.numerator,x.denominator]
        out[label]=dict(maximum_score=pair(maximum),maximizing_pattern_ids=sorted(maxids),maximizing_intervals=sorted(s for p in maxids for s in spanmap[p]),accepted_intervals=sorted(accepted),accepted_interval_count=len(accepted))
        if label in target:out[label].update(maximum_margin=pair(maxmargin),margin_maximizing_pattern_ids=sorted(marginids),margin_maximizing_intervals=sorted(s for p in marginids for s in spanmap[p]))
    return out
