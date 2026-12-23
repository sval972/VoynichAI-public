"""Exact uniform combination indexing, independent of the private witness rosters."""
from itertools import combinations
from math import comb


def unrank(population, sample, seed):
    if not 0 <= sample <= population or not 0 <= seed < comb(population,sample):
        raise ValueError("Invalid sample or seed")
    selected = []
    for index in range(population):
        left = sample-len(selected)
        if not left:
            break
        block = comb(population-index-1,left-1)
        if seed < block:
            selected.append(index)
        else:
            seed -= block
    return tuple(selected)


if __name__ == "__main__":
    for N in range(9):
        for n in range(N+1):
            for seed,expected in enumerate(combinations(range(N),n)):
                assert unrank(N,n,seed) == expected
    print("All combinations through population eight agree with enumeration.")
