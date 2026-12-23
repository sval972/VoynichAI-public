"""Causal earlier-line donor policies for same-shape word forecasts."""
from itertools import product
from typing import NamedTuple


class Donor(NamedTuple):
    line: int
    rank: int
    word: str
    cue: str


def shape(word):
    return len(word), word.startswith("q"), word.endswith("y")


def age_band(age):
    assert age >= 1
    if age <= 4:
        return 0
    return 1 if age <= 12 else 2


def choose(donors, line, rank, cue, audit):
    """The donor pool is in causal order and already matches target shape and roles.

    Return the latest prior-line donor, the preceding-shape match, and a
    different-cue donor in the matched choice's age band when available.
    """
    assert not donors or donors[-1].rank < rank
    key = shape(cue)
    if audit:
        pool = [d for d in donors if d.line < line]
        latest = max(pool, key=lambda d: d.rank, default=None)
        match = max((d for d in pool if shape(d.cue) == key), key=lambda d: d.rank, default=latest)
        if match == latest:
            return latest, match, latest, False
        placebo = max((d for d in pool if shape(d.cue) != key
                       and age_band(rank-d.rank) == age_band(rank-match.rank)),
                      key=lambda d: d.rank, default=None)
    else:
        latest = next((d for d in reversed(donors) if d.line < line), None)
        match = next((d for d in reversed(donors) if d.line < line and shape(d.cue) == key), latest)
        if match == latest:
            return latest, match, latest, False
        band = age_band(rank-match.rank)
        placebo = next((d for d in reversed(donors) if d.line < line and shape(d.cue) != key
                        and age_band(rank-d.rank) == band), None)
    return latest, match, placebo or latest, placebo is not None


def conditional_probability(probability, weight, word, donor, audit):
    assert 0 <= probability <= 1 and 0 <= weight < 1
    if donor is None:
        return probability
    hit = int(word == donor)
    if audit:
        return (1-weight)*probability+weight*hit
    return probability+(1-probability)*weight if hit else probability*(1-weight)


def qualify_donors():
    from fractions import Fraction as F
    from random import Random
    from time import monotonic

    donors = [Donor(1,4,"abcd","abc"),Donor(1,7,"dcba","abcde"),
              Donor(2,13,"abdc","xyzpq"),Donor(3,15,"bdca","abc")]
    expect = (donors[2],donors[0],donors[1],True)
    assert all(choose(donors,3,16,"xyx",mode)==expect for mode in (False,True))
    assert all(choose(donors,3,16,"abcde",mode)[:3]==(donors[2],)*3 for mode in (False,True))
    assert all(choose(donors,1,16,"abcde",mode)==(None,None,None,False) for mode in (False,True))
    without_placebo=(donors[0],donors[2],donors[3])
    assert choose(without_placebo,3,16,"xyx",False)==(donors[2],donors[0],donors[2],False)
    candidates = ("abcd","abdc","dcba")
    masses = (F(1,7),F(2,7),F(4,7))
    for donor, weight in product((*candidates,None),(F(0),F(1,3),F(9,10))):
        forecasts = [conditional_probability(p,weight,x,donor,False) for p,x in zip(masses,candidates,strict=True)]
        audit = [conditional_probability(p,weight,x,donor,True) for p,x in zip(masses,candidates,strict=True)]
        assert forecasts==audit and sum(audit)==1 and min(audit)>0

    rng=Random(2169)
    history=[]
    tokens=("abcb","acbb","aaaa","bbbb")
    cues=("abc","abcd","yfgh","qabc","abcde","qyr")
    situations=[]
    for step in range(2400):
        line=step//15
        context=rng.choice(cues)
        # A generous smaller same-shape causal pool, without input text.
        situations.append((tuple(history[-96:]),line,step,context))
        history.append(Donor(line,step,rng.choice(tokens),context))
    seconds=[]
    output=[]
    for audit in (False,True):
        start=monotonic()
        output.append([choose(pool,line,rank,cue,audit) for pool,line,rank,cue in situations])
        seconds.append(monotonic()-start)
    assert output[0]==output[1]
    used=sum(x[-1] for x in output[0])
    assert used>0
    return dict(status="CORE_PASS",invented_only=True,geometry_cases=len(situations),
                age_matched_cases=used,producer_seconds=seconds[0],audit_seconds=seconds[1])


if __name__ == "__main__":
    import json
    print(json.dumps(qualify_donors()))
