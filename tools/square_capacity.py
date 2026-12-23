"""Necessary conditions for anonymous word-bounded, distinct, nonerasing images.
Input consists of bytes words and anonymous integer profiles only.
"""
from collections import Counter, defaultdict


def placements(points, length):
    # Max disjoint copies, and (separately) max adjacent pairs of such copies.
    last = -1
    count = best = cursor = raw = 0
    endings = {}
    for start in points:
        if start >= last:
            count += 1
            last = start + length
        while points[cursor] + length <= start:
            best = max(best, endings[points[cursor] + length])
            cursor += 1
        raw += start in endings
        endings[start + length] = max(best, endings.get(start, -1) + 1)
    return count, max(endings.values()), raw


def census(words):
    mult = Counter(words)
    assert mult and all(type(w) is bytes and w for w in mult)
    bins = Counter()
    raw = 0
    for k in range(1, max(map(len, mult)) + 1):
        family = defaultdict(lambda: [0, 0])
        for word, mass in mult.items():
            starts = defaultdict(list)
            for i in range(len(word) - k + 1):
                starts[word[i:i+k]].append(i)
            for root, at in starts.items():
                c, d, q = (1, 0, 0) if len(at) == 1 else placements(at, k)
                raw += mass*q
                row = family[root]
                row[0] += mass*c
                row[1] += mass*d
        bins.update((k, c, d) for c, d in family.values())
    return sum(map(len, words)), bins, raw


def bound(bins, f, d):
    assert f > 0 and d >= 0
    return sum(n for (_, u, v), n in bins.items() if u >= f and v >= d)


def columns(bins, profiles):
    # Identical columns beyond m+1 cannot affect the optimum or a shortage.
    floor = min(f for f, _ in profiles)
    return [cell for cell, size in sorted(bins.items()) if cell[1] >= floor
            for _ in range(min(size, len(profiles)+1))]


def solve(bins, profiles):
    """Sparse Hungarian augmentations. Emit either Hall set or primal and dual."""
    req = [(f, d) for f, d in profiles if f]
    assert all(type(f) is type(d) is int and (0 <= d < f or f == d == 0)
               for f, d in profiles)
    if not req:
        return dict(cost=0, assignment=[], prices=[], potentials=[])
    cols = columns(bins, req)
    m, n = len(req), len(cols)
    a = [{j: f*(k-1) for j, (k, c, p) in enumerate(cols, 1) if c >= f and p >= d}
         for f, d in req]
    u, v, owner = [0]*(m+1), [0]*(n+1), [0]*(n+1)
    for i in range(1, m+1):
        owner[0] = i
        links, slack, seen = {}, {}, set()
        j = 0
        while owner[j]:
            seen.add(j)
            r = owner[j]
            for col, weight in a[r-1].items():
                if col in seen:
                    continue
                gap = weight-u[r]-v[col]
                if col not in slack or gap < slack[col]:
                    slack[col] = gap
                    links[col] = j
            if not slack:
                return dict(hall=sorted(owner[t]-1 for t in seen), neighbors=len(seen)-1)
            dest = min(slack, key=slack.get)
            delta = slack[dest]
            for t in seen:
                u[owner[t]] += delta
                v[t] -= delta
            for t in slack:
                slack[t] -= delta
            del slack[dest]
            j = dest
        while j:
            owner[j] = owner[links[j]]
            j = links[j]
    assignment = [None]*m
    for j in range(1, n+1):
        if owner[j]:
            assignment[owner[j]-1] = j-1
    return dict(cost=-v[0], assignment=assignment, prices=v[1:], potentials=u[1:])


def assess(data, profiles):
    size, bins, raw = data
    total, pairs = map(sum, zip(*profiles))
    plain = solve(bins, [(f, 0) for f, d in profiles])
    full = solve(bins, profiles)
    def verdict(proof):
        if 'hall' in proof:
            return ['shortage', len(proof['hall']), proof['neighbors']]
        return ['length' if total + proof['cost'] > size else 'open', proof['cost']]
    return dict(frequency=verdict(plain), squares=raw >= pairs, combined=verdict(full)), plain, full
