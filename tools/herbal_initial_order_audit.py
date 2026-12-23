"""Independent small-panel checks using physical leaf subsets and endpoint pairing recursion."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations


def valid_subset(edges):
    """Test exactly these separate physical transitions as one collection of paths."""
    parent = {}
    degrees = Counter()
    def root(x):
        while parent[x]!=x:
            x = parent[x]
        return x
    for a,b in edges:
        degrees.update((a,b))
        if degrees[a]>2 or degrees[b]>2:
            return False
        parent.setdefault(a,a)
        parent.setdefault(b,b)
        ra, rb = root(a),root(b)
        if ra==rb:
            return False
        parent[ra] = rb
    return True


def removals(pairs):
    changes = [(a,b) for a,b in pairs if a!=b]
    for k in range(len(changes),-1,-1):
        if any(valid_subset(subset) for subset in combinations(changes,k)):
            return len(changes)-k
    raise AssertionError("Empty set is always feasible")


@lru_cache(None)
def equal_distribution(state):
    """Pair a distinguished endpoint with every other labeled endpoint in turn."""
    if not state:
        return (1,)
    counts = list(state)
    counts[0] -= 1
    ways = [0]*(sum(state)//2+1)
    for j,available in enumerate(counts):
        if not available:
            continue
        other = counts.copy()
        other[j] -= 1
        tail = equal_distribution(tuple(sorted((n for n in other if n),reverse=True)))
        for k,count in enumerate(tail):
            ways[k+(j==0)] += available*count
    return tuple(ways)


def check(pairs, result):
    stock = Counter(item for pair in pairs for item in pair)
    ways = equal_distribution(tuple(sorted(stock.values(),reverse=True)))
    hits = sum(a==b for a,b in pairs)
    tail = Fraction(sum(ways[hits:]),sum(ways))
    declared = result["retained_boundaries"]
    available = {frozenset((a,b)) for a,b in pairs if a!=b}
    if not (result["n"] == len(pairs) and result["kinds"]==len(stock)
            and result["equal"]==hits and result["removed"]==removals(pairs)
            and Fraction(*result["same_tail"])==tail and valid_subset(declared)
            and all(frozenset(edge) in available for edge in declared)
            and result["removed"]==len(pairs)-hits-len(declared)):
        raise ValueError("Paired-initial audit failed")
