"""Compare ordinal repeat partners in a third recorded word sequence."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import comb


def earlier_partners(words):
    seen = defaultdict(list)
    for i,word in enumerate(words):
        if seen[word]:
            yield i,tuple(seen[word])
        seen[word].append(i)


def slots(words,shape):
    buckets = defaultdict(list)
    for i in range(1,len(words)-1):
        buckets[shape[words[i]]].append(i)
    return dict(buckets)


def chance_at_least_one(total,same,draws,audit=False):
    assert 0<=same<=total and 0<=draws<=total
    if draws>total-same:
        return Fraction(1)
    if audit:
        miss = Fraction(1)
        for i in range(draws):
            miss *= Fraction(total-same-i,total-i)
        return 1-miss
    return 1-Fraction(comb(total-same,draws),comb(total,draws))


def expectation(words,shape,counts,target,donors,audit=False):
    """Exact match chance at a nominated target with any nominated earlier donor."""
    endpoints = (0,len(words)-1)
    static = {words[i] for i in donors if i in endpoints}
    scaffold = shape[words[target]]
    donor_count = sum(i not in endpoints and shape[words[i]]==scaffold for i in donors)
    pool = counts.get(scaffold,Counter())
    if target in endpoints:
        word = words[target]
        return Fraction(1) if word in static else chance_at_least_one(pool.total(),pool[word],donor_count,audit)
    total = pool.total()
    assert total>0
    answer = Fraction(0)
    for word,n in pool.items():
        p = Fraction(1) if word in static else chance_at_least_one(total-1,n-1,donor_count,audit)
        answer += Fraction(n,total)*p
    return answer


def line_events(eva,cd,shape,audit=False):
    assert len(eva)==len(cd)
    counts = {k:Counter(cd[i] for i in positions) for k,positions in slots(cd,shape).items()}
    for target,donors in earlier_partners(eva):
        actual = any(cd[target]==cd[j] for j in donors)
        expected = expectation(cd,shape,counts,target,donors,audit)
        assert not (expected==0 and actual or expected==1 and not actual)
        yield target,donors,int(actual),expected


def rearrange(words,shape,rng,audit=False):
    changed = list(words)
    for _,positions in sorted(slots(words,shape).items()):
        values = [words[i] for i in positions]
        if audit:
            for i in range(len(values)-1,0,-1):
                j = rng.randrange(i+1)
                values[i],values[j] = values[j],values[i]
        else:
            rng.shuffle(values)
        for i,value in zip(positions,values,strict=True):
            changed[i] = value
    return changed
