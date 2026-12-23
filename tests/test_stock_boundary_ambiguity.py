from itertools import combinations,product
from tools.stock_boundary_ambiguity import segment


def test_enumeration():
    cuts=[tuple(c) for i in range(4) for c in combinations([1,2,3],i)]
    for s in map("".join,product("ab",repeat=4)):
        for obs in cuts:
            for vocab in ({"a","b"},{"ab","ba","a"},{"a","bb","abba"},{"aa","bb","b","a"}):
                out=segment(s,obs,vocab)
                options=[]
                for c in cuts:
                    ends=(0,*c,4)
                    if all(s[i:j] in vocab for i,j in zip(ends,ends[1:])):
                        options.append((len(set(c)^set(obs)),c))
                if not options:assert out is None;continue
                cost=min(x[0] for x in options)
                opts=[w for n,w in options if n==cost]
                always=set.intersection(*(set(v) for v in opts))
                possible=set.union(*(set(v) for v in opts))
                assert out==dict(cost=cost,count=len(opts),always=sorted(always),
                    optional=sorted(possible-always),never=sorted({1,2,3}-possible),
                    first=list(min(opts)),last=list(max(opts)))


def test_multiple_internal_parses_one_offset_vector():
    vocab={"".join(p) for p in product(["","a"],repeat=3)}-{""}
    assert segment("aa",[],vocab)["count"]==1
