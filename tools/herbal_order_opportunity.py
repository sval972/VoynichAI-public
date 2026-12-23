"""Exact design distribution for random leaf pairings of a pooled initial inventory."""
from collections import Counter
from itertools import permutations
from math import factorial, prod


def edge_counts(counts):
    """Enumerate multigraphs with the prescribed number of labeled endpoints of each type."""
    size = len(counts)
    edges = [(i, j) for i in range(size) for j in range(i, size)]
    remaining = list(counts)
    cells = {}

    def visit(k):
        if k == len(edges):
            if not any(remaining):
                yield cells.copy()
            return
        a, b = edges[k]
        maximum = remaining[a]//2 if a == b else min(remaining[a], remaining[b])
        for m in range(maximum+1):
            remaining[a] -= m
            remaining[b] -= m
            if m:
                cells[a, b] = m
            if b != size-1 or remaining[a] == 0:
                yield from visit(k+1)
            cells.pop((a,b), None)
            remaining[a] += m
            remaining[b] += m

    yield from visit(0)


def random_pairings(counts):
    if not counts or min(counts) < 1 or sum(counts) % 2:
        raise ValueError("Positive multiplicities and an even number of endpoints required")
    # Consecutive initial blocks can keep at most one leaf at each boundary.
    n = sum(counts)//2
    chains = {frozenset(tuple(sorted(e)) for e in zip(p,p[1:]))
              for p in permutations(range(len(counts)))}
    numerator = prod(factorial(k) for k in counts)
    frequencies = Counter()
    for cells in edge_counts(counts):
        loops = sum(m for (i,j),m in cells.items() if i==j)
        edges = {e for e in cells if e[0]!=e[1]}
        kept = loops + max(len(edges & chain) for chain in chains)
        divisor = 2**loops * prod(factorial(m) for m in cells.values())
        frequencies[n-kept] += numerator//divisor
    expected = factorial(2*n)//(2**n*factorial(n))
    if sum(frequencies.values()) != expected:
        raise ArithmeticError("Lost a pairing")
    return frequencies


if __name__ == "__main__":
    for counts in ([10,6,3,3], [8,5,3,2]):
        freq = random_pairings(counts)
        print(counts,sorted(freq.items()),"total",sum(freq.values()))
