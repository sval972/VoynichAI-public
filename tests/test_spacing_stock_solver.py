from itertools import combinations, product
from tools.spacing_stock_bounds import best_path, construct


def subsets(cuts):
    return [set(x) for n in range(len(cuts)+1) for x in combinations(cuts,n)]


def test_paths_against_all_segmentations():
    for symbols in product("ab",repeat=4):
        s="".join(symbols)
        for base in subsets([1,2,3]):
            for optional in subsets(sorted({1,2,3}-base)):
                for words in ({"a","b"},{"ab","ba","a"},{"a","bb","abba"}):
                    solutions=[]
                    for cut in subsets([1,2,3]):
                        points=[0,*sorted(cut),4]
                        if all(s[i:j] in words for i,j in zip(points,points[1:])):
                            solutions.append((len(base-cut)+len(cut-base-optional),tuple(sorted(cut))))
                    assert best_path(s,base,optional,words,max(map(len,words)))==min(solutions,default=None)


def test_recover_or_fail_on_singleton_stocks():
    # A width-one global table denotes a single word. One extra observed cut
    # on the second line can be erased to use the same word on both lines.
    lines=[("1","ab",[],[]),("2","ab",[1],[1])]
    cuts,cost=construct(lines,[["a"],[""],["b"]],"witness")
    assert cuts=={"1":[],"2":[]} and cost==1
    assert best_path("abab",set(),set(),{"ab"},2)==(1,(2,))
    # Disjoint one-sign lines have no possible cuts and require distinct words.
    assert all(not ({"a","b"} <= {"".join(p)}) for p in product(["","a","b","ab"],repeat=3))
    assert best_path("b",set(),set(),{"a"},1) is None
