from itertools import permutations,product
import numpy as np
from src.statistics import leaf_rename_capacity as s


def test_attainable_bounds_against_every_map():
    rng=np.random.default_rng(2269)
    for _ in range(16):
        R=rng.integers(0,2,size=(7,3))
        V=rng.integers(0,2,size=(7,3))
        R[0]=V[0]=1
        cells=[np.array([0,1,2]),np.array([3,4,5,6])]
        out,trial=s.pair(R,V,cells,0,1,True)
        answers=[]
        den=[int(R[:,i].sum()+V[:,j].sum()) for i,j in ((0,0),(1,1),(0,1),(1,0))]
        r=R[:,0]+2*R[:,1];v=V[:,0]+2*V[:,1]
        for a,b in product(permutations(range(3)),permutations(range(3,7))):
            t=s.columns(r,v[np.array(a+b)])
            answers.append(s.margin(t,den))
        assert out["states"] and (str(min(answers)),str(max(answers)))==(out["lower"],out["upper"])


def test_multiset_permutation_and_unenumerated_margin():
    raw=[0,0,1,1,2]
    assert len(list(s.orders(raw)))==s.number_orders(raw,200)==30
    assert len({tuple(x) for x in s.orders(raw)})==30
    # One identical, high-dimensional class: enumeration can censor, never the bounds.
    n=36
    R=np.array([[int(i%3==0),int(i%4==0)] for i in range(n)])
    V=R[::-1].copy()
    info,m=s.pair(R,V,[np.arange(n)],0,1,True)
    assert info["states"] is None and info["half_score"][0]<=info["half_score"][1]
