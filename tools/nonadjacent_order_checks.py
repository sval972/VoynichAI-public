"""Owned tests for scaffold probabilities and nonadjacent lexical order."""

from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations, product
from math import fsum
from random import Random

from src.statistics import nonadjacent_order as model


def orbit_checks():
    checks = 0
    words = ['zzz','aaa','bbb','aaa','ddd','eee','ccc','yyy']
    for interior in ((0,0,0,0,0,0),(0,1,0,0,1,1),(0,1,0,1,0,1),(0,0,0,1,1,1)):
        scaffolds = (2,*interior,3)
        cells = defaultdict(list)
        for i, key in enumerate(interior,1):
            cells[key].append(i)
        reference = defaultdict(lambda:[0,0])
        for states in product(*(permutations(words[i] for i in slots) for slots in cells.values())):
            permuted = words[:]
            for slots, state in zip(cells.values(),states,strict=True):
                for i,word in zip(slots,state,strict=True):
                    permuted[i]=word
            for i,j in combinations(range(1,len(words)-1),2):
                a,b = permuted[i],permuted[j]
                if j-i>=2 and model.remote(a,b):
                    reference[tuple(sorted((a,b)))][int(a>b)] += 1
        events = list(model.project(words,scaffolds))
        assert events==list(model.project(words,scaffolds,True))
        for e in events:
            actual = reference[e.a,e.b]
            projected = e.positive_slots,e.negative_slots
            assert sum(actual)==0 if not sum(projected) else sum(actual)>0
            if sum(actual):
                assert Fraction(actual[0],sum(actual))==Fraction(projected[0],sum(projected))
            checks += 1
    return checks


def qualify():
    exact_orbits = orbit_checks()
    known = {}
    pairs = tuple(combinations(('aaa','bbb','ccc'),2))
    for mode, probabilities in [('transitive',(.82,.95,.82)), ('cyclic',(.85,.15,.85)), ('iid',(.5,.5,.5))]:
        rng = Random(158000+len(known))
        rows = []
        for group in range(80):
            for (a,b),p in zip(pairs,probabilities,strict=True):
                positive = sum(rng.random()<p for _ in range(10))
                rows.append((str(group),model.Event(a,b,positive,10-positive,0,1,1)))
        rank,effects,cert = model.fit(rows[:180])
        assert cert['gradient']<=model.FIT_TOLERANCE and cert['pairs']==3
        held = [model.scores(e,rank,effects) for _,e in rows[180:]]
        gains = {law:fsum(x[law]-x['SCAFFOLD'] for x in held)/(10*len(held)) for law in model.LAWS}
        if mode=='transitive':
            assert gains['RANK']>.1 and gains['PAIR']-gains['RANK']<.01
        elif mode=='cyclic':
            assert gains['PAIR']>.1 and gains['PAIR']-gains['RANK']>.1
        else:
            assert all(gain<.01 for gain in gains.values())
        known[mode] = dict(test_events=10*len(held),gains=gains,fit=cert)
    # Nonadjacent direction is logically forced in this scaffold geometry.
    e = model.Event('aaa','bbb',1,0,0,1,0)
    assert not e.mutable and set(model.scores(e,{},{}).values())=={0.}
    e = model.Event('aaa','bbb',1,3,0,1,3)
    ranks,effects,_ = model.fit([('g1',e)])
    assert not effects and set(ranks.values())=={0.}
    return dict(status='PASS',source_payload_reads=0,exact_orbit_checks=exact_orbits,
                known_answers=known,one_group_pair_refused=True,forced_direction_invariant=True)
