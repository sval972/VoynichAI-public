"""Exact independent introductions under fixed or freely chosen tail order."""

from src.statistics.edit_seed_components import components


def minimum_starts(tail, neighbors, free, audit=False):
    internal = set(tail)
    rooted = {w for w in internal if neighbors[w] & free}
    edges = sorted((w,v) for w in internal for v in neighbors[w] & internal if w<v)
    parts = components(internal,edges,audit)
    unrooted = [part for part in parts if rooted.isdisjoint(part)]

    def starts(order):
        if audit:
            return [i for i,w in enumerate(order)
                    if w not in rooted and not neighbors[w].intersection(order[:i])]
        seen,missing = set(),[]
        for i,w in enumerate(order):
            if w not in rooted and neighbors[w].isdisjoint(seen):
                missing.append(i)
            seen.add(w)
        return missing

    forward = starts(tail)
    reverse = [len(tail)-1-i for i in starts(tail[::-1])]
    assert len(unrooted)<=min(len(forward),len(reverse))
    return dict(forward=forward,reverse=reverse,unrooted=unrooted,rooted=sorted(rooted))
