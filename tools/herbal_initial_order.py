"""Check paired initials against a single sequence of contiguous initial blocks."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction
from itertools import combinations
from math import comb, factorial


def _conflict(edges):
    """Return a set of edges of which at least one must be dropped to get paths."""
    graph = defaultdict(set)
    for a,b in edges:
        graph[a].add(b)
        graph[b].add(a)
    for a, neighbors in sorted(graph.items()):
        if len(neighbors)>2:
            return [tuple(sorted((a,b))) for b in sorted(neighbors)[:3]]
    seen = set()
    for start in sorted(graph):
        if start in seen:
            continue
        stack, component = [start], set()
        while stack:
            node = stack.pop()
            if node not in component:
                component.add(node)
                stack.extend(graph[node]-component)
        seen.update(component)
        if all(len(graph[node])==2 for node in component):
            return [edge for edge in sorted(edges) if edge[0] in component]
    return []


def best_bound(pairs):
    """Return an optimal set of retained nonidentical transitions, allowing leaf flips."""
    different = [tuple(sorted((a,b))) for a,b in pairs if a!=b]
    @lru_cache(None)
    def best(edges):
        conflict = _conflict(edges)
        if not conflict:
            return edges
        return max((best(edges-{edge}) for edge in conflict),
                   key=lambda result:(len(result),tuple(sorted(result))))
    retained = best(frozenset(different))
    return len(different)-len(retained),sorted(retained)


def same_tail(counts, observed):
    """Exact upper tail for same-initial pairs in a uniformly random pairing of labeled endpoints."""
    total = sum(counts)
    if total<2 or total%2 or not 0<=observed<=total//2 or min(counts)<1:
        raise ValueError("Invalid pairing geometry")
    # Selecting k disjoint pairs of equal symbols, before pairing all remaining endpoints,
    # gives the kth binomial moment E[choose(X,k)]. Invert its finite triangular system.
    poly = [1]
    for c in counts:
        choices = [factorial(c)//(factorial(c-2*k)*2**k*factorial(k)) for k in range(c//2+1)]
        product = [0]*(len(poly)+len(choices)-1)
        for i,left in enumerate(poly):
            for j,right in enumerate(choices):
                product[i+j] += left*right
        poly = product
    def pairings(n):
        return factorial(n)//(2**(n//2)*factorial(n//2))
    exactly = [0]*len(poly)
    for k in reversed(range(len(poly))):
        moment_count = poly[k]*pairings(total-2*k)
        exactly[k] = moment_count-sum(comb(i,k)*exactly[i] for i in range(k+1,len(poly)))
    if min(exactly)<0 or sum(exactly)!=pairings(total):
        raise ArithmeticError("Pairing counts did not normalize")
    return Fraction(sum(exactly[observed:]),pairings(total))


def summarize(pairs):
    counts = Counter(x for pair in pairs for x in pair)
    equal = sum(a==b for a,b in pairs)
    missed, retained = best_bound(pairs)
    p = same_tail(tuple(counts.values()),equal)
    return dict(n=len(pairs), kinds=len(counts), equal=equal, removed=missed,
                retained_boundaries=retained, same_tail=[p.numerator,p.denominator])


def four_bins(pairs, target=(10,6,3,3)):
    """Match an unordered frequency profile with contiguous known alphabet classes."""
    target = sorted(target, reverse=True)
    if len(target) != 4 or min(target) < 1 or sum(target) != 2 * len(pairs):
        raise ValueError("Expected four positive frequencies covering all endpoints")
    counts = Counter(x for pair in pairs for x in pair)
    letters = sorted(counts)
    if len(letters)<4:
        raise ValueError("Four nonempty contiguous classes required")
    def classes(cuts):
        points = (0,*cuts,len(letters))
        return [letters[a:b] for a,b in zip(points,points[1:])]
    def error(cuts):
        sizes = sorted((sum(counts[c] for c in group) for group in classes(cuts)),
                       reverse=True)
        return sum(abs(s-t) for s,t in zip(sizes,target)), cuts
    cuts = min(combinations(range(1,len(letters)),3),key=error)
    mapping = {letter:i for i,group in enumerate(classes(cuts)) for letter in group}
    return [(mapping[a],mapping[b]) for a,b in pairs]
