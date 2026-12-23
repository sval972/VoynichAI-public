"""Fictitious integer tokens only. No archive imports."""
from collections import Counter
from itertools import combinations, product
from math import comb


def inventories(sheets):
    return [Counter(v for i,lines in enumerate(sheets) if j!=i
                    for line in lines for v in line) for j in (None,*range(5))]


def direct(sheets):
    bags = inventories(sheets)
    full,*others = bags
    single = sum(n==1 for n in full.values())
    total = sum(comb(n,2) for n in full.values())
    within = sum(comb(n,2) for b in others for n in b.values())-3*total
    private = sum(len(full)-len(b) for b in others)
    by_type = {}
    labels = []
    for i,lines in enumerate(sheets):
        for j,line in enumerate(lines):
            for token in line:
                by_type.setdefault(token,[]).append((i,j))
                labels.append((i,token))
    repeated = across_lines = 0
    for locs in by_type.values():
        if len({i for i,j in locs})==1 and len(locs)>1:
            repeated += 1
            across_lines += len(set(locs))>1
    assert repeated==private-single
    pairs = Counter(i==j for (i,x),(j,y) in combinations(labels,2) if x==y)
    assert (within,total-within)==(pairs[True],pairs[False])
    def squares(b):
        return sum(n*n for n in b.values())
    assert sum(squares(b) for b in others)-3*squares(full)==2*within+len(labels)
    return single,repeated,within,total-within,across_lines


def main():
    for a,b,c,d,e,f,g,h in product(range(3),repeat=8):
        direct([[[a,b],[c]],[[d,e]],[[f]],[[g]],[[h]]])
    # Same labelled capacities and complete type multiplicities on all six panels.
    rest = [[[2,3]],[[2,4]],[[3,5]],[[6,6]]]
    left = [[[0,0],[1,1]],*rest]
    right = [[[0,1],[0,1]],*rest]
    assert inventories(left)==inventories(right)
    assert [[len(l) for l in s] for s in left]==[[len(l) for l in s] for s in right]
    assert direct(left)==(2,3,3,2,0)
    assert direct(right)==(2,3,3,2,2)
    # Same singleton difference and sheet sizes, different original singleton losses.
    cases = ([[[0,1]],[[1,2]],[[3]],[[3]],[[3]]],
             [[[0,0]],[[2,2]],[[3]],[[3]],[[3]]])
    for example,loss in zip(cases,[1,0]):
        full,omitted,*_ = inventories(example)
        assert sum(n==1 and k not in omitted for k,n in full.items())==loss
        assert sum(n==1 for n in full.values())==sum(n==1 for n in omitted.values())
    print("6561 allocations, singleton cancellation and line alternatives passed")


if __name__=="__main__" and __debug__:
    main()
