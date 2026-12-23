"""Exact extrema of local scores under choices of intact recorded lines."""
from collections import defaultdict
from itertools import product
from typing import NamedTuple


class Factor(NamedTuple):
    lines: tuple[int, ...]
    scores: tuple[tuple, ...]


def add(a, b):
    return tuple(x + y for x, y in zip(a, b, strict=True))


def evaluate_factor(factor, values):
    index = 0
    for line in factor.lines:
        index = 2 * index + values[line]
    return factor.scores[index]


def structure(factors, order):
    positions = {line: j for j,line in enumerate(order)}
    ends = {}
    deadlines = defaultdict(list)
    for factor in factors:
        if not factor.lines:
            continue
        cut = max(positions[k] for k in factor.lines)
        deadlines[cut].append(factor)
        for k in factor.lines:
            ends[k] = max(ends.get(k,0),cut)
    assert set(ends) == set(order)
    return ends, deadlines


def frontier_width(factors, reverse=False):
    order = sorted({line for f in factors for line in f.lines}, reverse=reverse)
    ends, _ = structure(factors, order)
    living = []
    width = 0
    for i, line in enumerate(order):
        width = max(width, len(living) + 1)
        living = [k for k in (*living, line) if ends[k] > i]
    assert not living
    return width


def bounds(factors, columns, reverse=False, cap=12):
    """Each returned component uses a coherent whole-line assignment."""
    zero = (0,) * columns
    constant = zero
    for factor in factors:
        assert len(factor.scores) == 2**len(factor.lines)
        assert len(set(factor.lines)) == len(factor.lines)
        assert all(len(row) == columns for row in factor.scores)
        if not factor.lines:
            constant = add(constant, factor.scores[0])
    order = sorted({k for f in factors for k in f.lines},reverse=reverse)
    ends, deadlines = structure(factors, order)
    live = []
    best = {(): (constant,constant)}
    maximum_states = 1
    visited = 0
    for i, line in enumerate(order):
        extended = [*live, line]
        assert len(extended) <= cap, (line, len(extended), "frontier width cap")
        new_live = [k for k in extended if ends[k] > i]
        receiving = {}
        for key, (minimum, maximum) in best.items():
            for chosen in (0, 1):
                assignment = dict(zip(extended,(*key,chosen),strict=True))
                margin = zero
                for factor in deadlines[i]:
                    margin = add(margin,evaluate_factor(factor,assignment))
                value = tuple(assignment[k] for k in new_live)
                low, high = add(minimum,margin),add(maximum,margin)
                if value in receiving:
                    other_low,other_high=receiving[value]
                    low=tuple(min(a,b) for a,b in zip(low,other_low,strict=True))
                    high=tuple(max(a,b) for a,b in zip(high,other_high,strict=True))
                receiving[value]=low,high
                visited += 1
        best, live = receiving, new_live
        maximum_states = max(maximum_states,len(best))
    assert not live and len(best)==1 and () in best
    return best[()],dict(maximum_states=maximum_states,visited=visited)


def corner(factors, columns, reading):
    result=(0,)*columns
    for factor in factors:
        result=add(result,factor.scores[(2**len(factor.lines)-1)*reading])
    return result


def qualify_line_bounds():
    from fractions import Fraction as F
    from random import Random
    from time import monotonic

    rng=Random(2170)
    comparisons=0
    for n in range(1,9):
        for _ in range(12):
            factors=[Factor((),((2,F(1,7)),))]
            for i in range(24):
                size=rng.randrange(1,min(n,3)+1)
                support=tuple(sorted(rng.sample(range(n),size),reverse=bool(i%2)))
                scores=tuple((rng.randrange(-2,3),F(rng.randrange(-9,9),17)) for _ in range(2**size))
                factors.append(Factor(support,scores))
            direct=[]
            for values in product((0,1),repeat=n):
                score=(0,F(0))
                for factor in factors:
                    score=add(score,evaluate_factor(factor,values))
                direct.append(score)
            expected=tuple(map(min,zip(*direct,strict=True))),tuple(map(max,zip(*direct,strict=True)))
            for direction in (False,True):
                assert bounds(factors,2,direction)[0]==expected
            assert corner(factors,2,0)==direct[0] and corner(factors,2,1)==direct[-1]
            comparisons+=1

    # A page-shaped factor graph. Each role contributes only consecutive
    # triples along its own original sequence.
    factors=[]
    for role in range(3):
        positions=sorted(rng.sample(range(213),150))
        for support in zip(positions,positions[1:],positions[2:]):
            scores=tuple((rng.randrange(6),rng.randrange(-4,5)) for _ in range(8))
            factors.append(Factor(support,scores))
    timings,stats,answers=[],[],[]
    for reverse in (False,True):
        start=monotonic()
        a,b=bounds(factors,2,reverse)
        timings.append(monotonic()-start)
        answers.append(a)
        stats.append(b)
    assert answers[0]==answers[1]
    return dict(status="CORE_PASS",invented_only=True,enumerated_graphs=comparisons,
                benchmark_factors=len(factors),frontier_width=[frontier_width(factors,r) for r in (False,True)],
                states=[s["maximum_states"] for s in stats],
                producer_seconds=timings[0],auditor_seconds=timings[1])


if __name__ == "__main__":
    import json
    print(json.dumps(qualify_line_bounds()))
