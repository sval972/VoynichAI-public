"""Exhaustively check the fixed-count retention and line-style laws."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import prod

from src.statistics import local_q_retention as model


def qualify():
    cases = 0
    for sizes,odds in (((2,1,2),(F(1,2),F(4,3),F(3))),((3,1,2),(F(1),F(1),F(1))),
                       ((3,2,1),(F(2),F(1,3),F(1,2)))):
        labels = tuple(i for i,n in enumerate(sizes) for _ in range(n))
        for marked in range(len(labels)+1):
            counts = Counter()
            for chosen in combinations(range(len(labels)),marked):
                allocation = Counter(labels[i] for i in chosen)
                counts[tuple(allocation[i] for i in range(len(sizes)))] += 1
            extremes = []
            for tilt in (1,2):
                weights = {}
                for allocation,n in counts.items():
                    e = sum(model.agreements(size,k) for size,k in zip(sizes,allocation,strict=True))
                    w = n*prod((w**k for w,k in zip(odds,allocation,strict=True)),start=F(1))*tilt**e
                    weights[allocation] = w,e
                    extremes.append(e)
                total = sum(w for w,e in weights.values())
                moment = sum(w*e for w,e in weights.values())
                assert (total,moment)==model.partition(sizes,odds,marked,tilt)==model.partition(sizes,odds,marked,tilt,True)
                assert (min(extremes),max(extremes))==model.extremes(sizes,marked)
                for allocation,(w,e) in weights.items():
                    result = model.score(sizes,allocation,odds,tilt)
                    assert result==model.score(sizes,allocation,odds,tilt,True)
                    assert F(result['probability_exact'])==w/total and result['observed']==e
                    assert F(result['expected_exact'])==moment/total
                    cases += 1
    low = model.score((2,2),(1,1),(F(1),F(1)),2)
    high = model.score((2,2),(2,0),(F(1),F(1)),2)
    # The mixed count vector has four labeled allocations. Compare the
    # retention lift over uniform allocation for each count vector.
    assert F(low['probability_exact'])/F(4,6)<F(high['probability_exact'])/F(1,6)
    style = model.score((2,2),(2,0),(F(4),F(1,4)),1)
    assert F(style['probability_exact'])>F(high['probability_exact'])
    return dict(status='PASS',source_payload_reads=0,exhaustive_count_allocations=cases,
                independent_forward_backward_partition=True,exact_moments_and_extremes=True,
                specific_retention_and_other_form_style_controls=True)
