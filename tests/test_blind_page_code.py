from collections import Counter
import numpy as np
from src.statistics import blind_page_code as study


def test_hidden_identity_with_equal_page_volumes():
    rng=np.random.default_rng(77)
    pages=[Counter({str(w):1 for w in rng.choice(34,size=12,replace=False)}) for _ in range(19)]
    perm=rng.permutation(len(pages))
    other=[Counter({"hidden"+str(34-int(w)):v for w,v in pages[i].items()}) for i in perm]
    found,log=study.solve(pages,other,True)
    assert list(perm[found["BLIND_GRAPH"]])==list(range(len(pages)))
    assert len(set(found["VOLUME"]))==len(pages)
    assert len(log["objective"])==len(log["swaps"])+1


def test_disjoint_line_rosters_are_aggregated_separately():
    folds={"a":0,"b":1}
    pages=study.inventories({("a","ar","1"):["a"],("b","br","2"):["x"],("b","br","17"):["y","y"]},folds,0)
    assert dict(pages)=={("b","br"):Counter(x=1,y=2)}


def test_only_provided_bag_features_drive_assignment():
    source=[Counter(a=i,b=11-i,c=i%3) for i in range(1,10)]
    source=[+c for c in source]
    target=[Counter({"x"+k:n for k,n in c.items()}) for c in source[::-1]]
    a=study.solve(source,target,True)[0]
    assert a["BLIND_GRAPH"]==list(range(8,-1,-1))
