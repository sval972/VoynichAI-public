from itertools import combinations,product
from src.statistics import herbal_global_assignment as s


def test_exact_all_small_graphs():
    gs=list("abc")
    for mask in range(512):
        edges={g:{t for j,t in enumerate(gs) if mask & (1<<(3*i+j))} for i,g in enumerate(gs)}
        options=[list(ts)+[None] for ts in edges.values()]
        assignments=[set((g,t) for g,t in zip(gs,c) if t is not None) for c in product(*options)
                     if len([t for t in c if t is not None])==len({t for t in c if t is not None})]
        n=max(map(len,assignments))
        best=[a for a in assignments if len(a)==n]
        true=[sum(g==t for g,t in a) for a in best]
        for audit in (True,False):
            r,cert=s.measures(edges,audit)
            assert (r["max_assigned"],r["min_correct"],r["max_correct"])==(n,min(true),max(true))
            assert set(cert["forced"])==set.intersection(*best)


def test_two_sections_and_wrong_shared_words():
    h={"x":["the","rose"],"y":["the","mint"],"z":["pine"]}
    q={"x":{"OPEN":["rose","mint","the"],"LATE":["rose"]},"y":{"OPEN":["rose"],"LATE":["mint"]}}
    for audit in (True,False):
        b=s.graphs(q,h,audit)
        assert b["BOTH"]=={"x":{"x"},"y":set()}
        assert b["SHIFTED_BOTH"]=={"x":{"y"},"y":{"x"}}
        r,_=s.measures(b["OPEN"],audit)
        assert r["forced_total"]==2 and r["forced_correct"]==0
