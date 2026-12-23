"""Exhaustive owned references for third-reading ordinal equality."""

from fractions import Fraction
from itertools import permutations, product
from random import Random

from src.statistics import ordinal_repeat_agreement as model


def qualify():
    cases = [
        (('a','b','a','b','c','a','a'),(0,1,0,1,2,0,0),{k:(1,0) for k in range(3)}),
        (('a','a','b','a','b','a'),(0,2,1,0,1,2),{0:(1,0),1:(1,1),2:(2,1)}),
        (('a','b','a','a','b','b'),(0,1,0,0,2,2),{0:(1,0),1:(1,0),2:(1,0)}),
        (('a','b','a','a'),(0,1,2,0),{0:(1,0),1:(1,0),2:(1,0)}),
        (('a','b','a','b','c','a','a'),(0,0,1,2,0,1,0),{k:(1,0) for k in range(3)}),
    ]
    compared,permuted = 0,0
    differences = []
    for eva,cd,shape in cases:
        cells = list(model.slots(cd,shape).values())
        layouts = []
        for product_cells in product(*(permutations(cd[i] for i in s) for s in cells)):
            row = list(cd)
            for positions,values in zip(cells,product_cells,strict=True):
                for i,value in zip(positions,values,strict=True):
                    row[i]=value
            layouts.append(row)
        events = list(model.line_events(eva,cd,shape))
        assert events==list(model.line_events(eva,cd,shape,True))
        for t,donors,actual,expected in events:
            assert expected==Fraction(sum(any(r[t]==r[d] for d in donors) for r in layouts),len(layouts))
            compared += 1
        permuted += len(layouts)
        differences.append(sum(actual-expected for _,_,actual,expected in events))
        for seed in range(20):
            a,b = [model.rearrange(cd,shape,Random(seed),audit) for audit in (False,True)]
            assert a==b and a[0]==cd[0] and a[-1]==cd[-1]
            assert [shape[w] for w in a]==[shape[w] for w in cd]
            assert sorted(a)==sorted(cd)
    assert differences[0]>0 and differences[1]==0 and differences[-1]<0
    return dict(status='PASS',source_payload_reads=0,exact_event_comparisons=compared,
                labeled_permutations=permuted,randomized_path_comparisons=100,
                multiple_donors_and_endpoints=True,owned_positive_and_negative=True)
