"""Conditional count and cut forecasts given exact total length descriptions."""

from collections import Counter
from fractions import Fraction as F
from itertools import product

from src.statistics.paired_cut_recovery import word_weights


LAWS = ('COUNT','LENGTH','SPELL')


def word_roles(anchors,k):
    first,last = anchors
    assert not (first and last) and k in (1,2)
    if k==1:
        return ('FIRST' if first else 'LAST' if last else 'BODY',)
    return 'FIRST' if first else 'BODY','LAST' if last else 'BODY'


def total_shape(shapes):
    return tuple(map(sum,zip(*shapes,strict=True)))


def fit_counts(spans):
    broad = Counter()
    fine = Counter()
    for anchors,shape,k in spans:
        broad[anchors,k] += 1
        fine[anchors,shape,k] += 1
    return broad,fine


def count_prior(counts,anchors,shape):
    broad,fine = counts
    a,b = (broad[anchors,k] for k in (1,2))
    marginal = F(2*a+1,2*a+2*b+2)
    a,b = (fine[anchors,shape,k] for k in (1,2))
    p = (a+8*marginal)/(a+b+8)
    return {1:p,2:1-p}


def shape_prior(model,role):
    types = model['type_counts']
    return {shape:F(2*model['length'][role,shape]+1,2*model['roles'][role]+len(types)) for shape in types}


def normalizer(total,role,model,audit=False):
    priors = [shape_prior(model,r) for r in role]
    if len(role)==1:
        return priors[0].get(total,F())
    a,b = priors
    if audit:
        return sum((x*y for (l,x),(r,y) in product(a.items(),b.items()) if total_shape((l,r))==total),F())
    return sum((x*b.get(tuple(n-i for n,i in zip(total,l,strict=True)),F()) for l,x in a.items()),F())


def forecast(candidates,anchors,shape,shapes,fit,counts,audit=False,norms=None):
    assert len(set(candidates))==len(candidates) and {len(c) for c in candidates}=={1,2}
    prior = count_prior(counts,anchors,shape)
    weights = {law:[] for law in LAWS}
    normalization = {} if norms is None else norms
    multiplicity = Counter(map(len,candidates))
    for words in candidates:
        k = len(words)
        roles = word_roles(anchors,k)
        key = shape,roles
        if key not in normalization:
            normalization[key] = normalizer(shape,roles,fit,audit)
        scale = normalization[key]
        assert scale>0 and total_shape([shapes[w] for w in words])==shape
        local = [word_weights(w,r,shapes[w],fit) for w,r in zip(words,roles,strict=True)]
        length,spell = local[0] if k==1 else (local[0][0]*local[1][0],local[0][1]*local[1][1])
        weights['COUNT'].append(prior[k]/multiplicity[k])
        weights['LENGTH'].append(prior[k]*length/scale)
        weights['SPELL'].append(prior[k]*spell/scale)
    output = {}
    for law,values in weights.items():
        if audit:
            output[law] = [F(1)/(1+sum(y/x for j,y in enumerate(values) if i!=j)) for i,x in enumerate(values)]
        else:
            output[law] = [v/sum(values) for v in values]
        assert sum(output[law])==1 and all(v>0 for v in output[law])
    return output
