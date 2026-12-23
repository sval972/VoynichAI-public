"""Finite complete-pair checks for reset, phase retention and phase advance."""

from itertools import product
from math import exp, fsum, log

from src.statistics import line_phase_pair as model


def qualify():
    phases = (0,1,0,1)
    patterns = list(product((0,1),repeat=len(phases)))
    rows = []
    for a,b in product(patterns,repeat=2):
        left = [(0.,p,y) for p,y in zip(phases,a,strict=True)]
        right = [(0.,p,y) for p,y in zip(phases,b,strict=True)]
        values = [model.paired(model.emission(left,log(3),audit),model.emission(right,log(3),audit),1,audit)
                  for audit in (False,True)]
        assert all(abs(values[0][law]-values[1][law])<1e-12 for law in values[0])
        rows.append(values[0])
    for truth in rows[0]:
        assert abs(fsum(exp(row[truth]) for row in rows)-1)<1e-12
        expectation = {law:fsum(exp(row[truth])*row[law] for row in rows) for law in rows[0]}
        assert max(expectation,key=expectation.get)==truth
    a,b = [-10.,-12.],[-20.,-18.]
    odd = model.paired(a,b,1)
    even = model.paired(a,b,0)
    assert odd['CARRY']>odd['RESET']>odd['STABLE'] and even['CARRY']==even['STABLE']
    assert len(set(model.paired([-3.,-3.],[-5.,-5.],1).values()))==1
    e = model.events(['y','qa','aba','qz'],[3,1,2,1])
    assert [p for _,_,p,_ in e]==[1,0,0] and [q for _,_,_,q in e]==[1,0,1]
    assert e[0][0]==(1,'SECOND',1) and e[-1][0]==(0,'FINAL',1)
    fits = [[(e[0][0],e[0][1],p,p^origin) for p in phases*3] for origin in (0,1)]*30
    counts = model.nuisance(fits)
    assert model.fit_strength(fits,counts)==model.fit_strength(fits,counts,True)
    assert model.fit_strength(fits,counts)[0]==1
    neutral = [[(e[0][0],e[0][1],p,y) for p,y in zip(phases,ys,strict=True)] for ys in patterns]
    assert model.fit_strength(neutral,model.nuisance(neutral))[0]==0
    return dict(status='PASS',source_payload_reads=0,enumerated_pair_outcomes=len(rows),
                normalized_and_distinguishable_three_laws=True,exact_odd_even_control=True,
                selected_strength_and_neutral_control=True,actual_first_word_count_only=True)
