from itertools import permutations
import numpy as np
from src.statistics import currier_key_ceiling as s


def test_exact_integer_primal_and_dual_agree_with_exhaustive_keys():
    rng=np.random.default_rng(2278)
    for n in range(1,7):
        for _ in range(8):
            m=rng.integers(-10**6,100,size=(n,n))
            r=s.assignment(m)
            assert r["score"]==max(sum(m[i,j] for i,j in enumerate(p)) for p in permutations(range(n)))
            assert (np.array(r["u"])[:,None]+np.array(r["v"])>=m).all()


def test_optimal_keys_separate_consistency_and_frequency_failures():
    for tag,target in (("common","FITTED_KEY_WITHIN_MARGIN"),("context","CONSISTENCY_COST"),("hist","EVEN_POSITION_KEYS_SHORT")):
        by={}
        for i in range(24):
            style="A" if i%2 else "B"
            counts=[[100,0],[100,0]] if style=="A" else {"common":[[0,100],[0,100]],"context":[[100,0],[0,100]],"hist":[[50,50],[50,50]]}[tag]
            by[str(i)]={(style,"",2,j,True):np.array(v) for j,v in enumerate(counts)}
        out=s.solve(by,"ab",True,lambda g,r:None)
        for group in out.values():assert s.evaluate(group,11)["status"]==target
