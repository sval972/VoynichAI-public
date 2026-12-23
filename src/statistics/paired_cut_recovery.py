"""Three exact conditional forecasts on the same supplied two-word parses."""

from collections import Counter
from fractions import Fraction as F


LAWS = ('LENGTH','SPELL','EDGE')


def edge_context(pair,roles):
    return (*roles,*(min(8,len(w)) for w in pair))


def edge_flags(pair):
    return int(pair[0].endswith('y')),int(pair[1].startswith('q'))


def fit(tokens,windows,shapes):
    length = Counter()
    word = Counter()
    roles = Counter()
    edges = Counter()
    global_edges = Counter()
    for w,r in tokens:
        if w in shapes:
            length[r,shapes[w]] += 1
            word[r,w] += 1
            roles[r] += 1
    for pair,role in windows:
        flags = edge_flags(pair)
        edges[edge_context(pair,role),flags] += 1
        global_edges[flags] += 1
    return dict(length=length,word=word,roles=roles,edges=edges,global_edges=global_edges,
                type_counts=Counter(shapes.values()))


def word_weights(word,role,shape,model):
    length = model['length'][role,shape]
    types = model['type_counts']
    p_shape = F(2*length+1,2*model['roles'][role]+len(types))
    uniform = F(1,types[shape])
    lexical = F(2*model['word'][role,word]+1,2*length+types[shape])
    return p_shape*uniform,p_shape*lexical


def edge_factor(pair,roles,model):
    context = edge_context(pair,roles)
    global_counts = model['global_edges']
    total = global_counts.total()
    keys = ((0,0),(0,1),(1,0),(1,1))
    smooth = {k:model['edges'][context,k]+8*F(2*global_counts[k]+1,2*total+4) for k in keys}
    y,q = edge_flags(pair)
    return (sum(smooth.values())*smooth[y,q]/
            ((smooth[y,0]+smooth[y,1])*(smooth[0,q]+smooth[1,q])))


def forecasts(candidates,roles,shapes,model,audit=False):
    assert len(set(candidates))==len(candidates)>=2
    weights = {law:[] for law in LAWS}
    for a,b in candidates:
        left,right = [word_weights(w,r,shapes[w],model) for w,r in zip((a,b),roles,strict=True)]
        weights['LENGTH'].append(left[0]*right[0])
        weights['SPELL'].append(left[1]*right[1])
        weights['EDGE'].append(left[1]*right[1]*edge_factor((a,b),roles,model))
    if audit:
        output = {k:[F(1)/(1+sum(z/w for j,z in enumerate(row) if i!=j))
                     for i,w in enumerate(row)] for k,row in weights.items()}
    else:
        output = {k:[w/sum(row) for w in row] for k,row in weights.items()}
    assert all(sum(row)==1 and all(0<w<1 for w in row) for row in output.values())
    return output
