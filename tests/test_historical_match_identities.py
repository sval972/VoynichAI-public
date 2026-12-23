from itertools import combinations, product
from src.statistics.historical_match_identities import identity_range, page_result


def test_all_two_by_three_graphs():
    for entries in product((None,False,True), repeat=6):
        edges=[entries[:3],entries[3:]]
        paths=[]
        for n in range(3):
            for a in combinations(range(2),n):
                for b in combinations(range(3),n):
                    selected=[edges[i][j] for i,j in zip(a,b)]
                    if None not in selected:
                        paths.append((n,sum(selected)))
        size=max(n for n,_ in paths)
        ids=[v for n,v in paths if n==size]
        for audit in (False,True):
            assert identity_range(edges,3,audit)==(size,min(ids),max(ids))


def test_blocks_never_bridge_missing_words():
    line=[("wr","word",True)]*5
    lines={str(i):v for i,v in enumerate(([None],line,line,line,line[:3],line))}
    for audit in (False,True):
        r=page_result(lines,audit)
        assert r["coverage"]["eligible"]==1 and r["coverage"]["excluded_record"]==1
        assert r["panels"]["marked_exact"]==[4,4,4]
        assert r["panels"]["all_near"]==[0,0,0]
