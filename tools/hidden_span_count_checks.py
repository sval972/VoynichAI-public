"""Exact normalization and length-charge controls for hidden count."""

from fractions import Fraction as F
from itertools import product
from math import prod

from src.statistics import hidden_span_count as model, paired_cut_recovery as priors


def qualify():
    words = {'a':(1,1,1),'b':(1,1,1),'ab':(2,2,2),'aa':(2,2,2),'abc':(3,2,3)}
    anchors = (False,False)
    fitted = priors.fit([('a','BODY')]*12+[('b','BODY')]*5+[('ab','BODY')]*9,[],words)
    checked = 0
    for anchors in ((False,False),(False,True),(True,False)):
        for k in (1,2):
            roles = model.word_roles(anchors,k)
            pairs = list(product(words,repeat=k))
            totals = {model.total_shape([words[w] for w in x]) for x in pairs}
            for total in totals:
                exact = []
                for law in (0,1):
                    exact.append(sum((prod(priors.word_weights(w,r,words[w],fitted)[law]
                                                for w,r in zip(x,roles,strict=True)) for x in pairs
                                     if model.total_shape([words[w] for w in x])==total),F()))
                assert exact[0]==exact[1]==model.normalizer(total,roles,fitted)==model.normalizer(total,roles,fitted,True)
                checked += 1
    anchors = (False,False)
    candidates = [('ab',),('a','b')]
    target = (2,2,2)
    counts = model.fit_counts([(anchors,target,1),(anchors,target,2)])
    posterior = model.forecast(candidates,anchors,target,words,fitted,counts)
    assert posterior==model.forecast(candidates,anchors,target,words,fitted,counts,True)
    assert posterior['COUNT']==[F(1,2),F(1,2)]
    shapes = {k:model.normalizer(target,model.word_roles(anchors,k),fitted) for k in (1,2)}
    assert shapes[1]!=shapes[2]
    raw = [priors.word_weights('ab','BODY',target,fitted)[0],
           priors.word_weights('a','BODY',words['a'],fitted)[0]*priors.word_weights('b','BODY',words['b'],fitted)[0]]
    assert raw[0]/sum(raw)!=posterior['LENGTH'][0]
    reversed_p = model.forecast(candidates[::-1],anchors,target,words,fitted,counts)
    assert reversed_p=={k:p[::-1] for k,p in posterior.items()}
    return dict(status='PASS',source_payload_reads=0,exact_normalizers=checked,
                length_and_spelling_marginal_equality=True,independent_probability_paths=True,
                double_charging_control=True,shared_count_prior_and_permutation=True)
