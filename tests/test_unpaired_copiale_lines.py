from collections import Counter
from random import Random
from itertools import permutations
import numpy as np
from src.statistics.unpaired_copiale_lines import pairing, fit_world, halves, evaluate


def test_assignment_certificate():
    rng=Random(3)
    for n in (1,4,6):
        costs=np.array([[rng.randrange(8)/9 for i in range(n)] for j in range(n)])
        order=pairing(costs,True)
        rounded=np.rint(costs*1e6)
        assert sum(rounded[i,j] for i,j in enumerate(order))==min(sum(rounded[i,j] for i,j in enumerate(p)) for p in permutations(range(n)))


def test_hidden_pairs_and_nonoverlap():
    rng=Random(2336)
    rows=[]
    for p in range(1,21):
        for j in range(8):
            x=Counter(rng.choices("pqrst",k=4+j*3))
            y=Counter(a=x["p"]+x["q"],b=x["r"],c=x["s"]+x["t"])
            rows.append((p,x,+y))
    worlds={w:fit_world(rows,0,w,True) for w in ("same","disjoint")}
    a=worlds["same"][0]["LATENT"]
    assert a["correct"]==a["line_pairs"] and a["mapping"]==dict(zip("pqrst","aabcc"))
    assert set(worlds["same"][2]).isdisjoint(worlds["disjoint"][2])
    assert worlds["disjoint"][0]["LATENT"]["correct"]==0
    key={c:[dict(kind="LETTER_OR_CHUNK",value=v)] for c,v in zip("pqrst","aabcc")}
    assert evaluate(rows,0,worlds,key)["same_LATENT"]["held_rate"]==1
    for h in halves(rows,0).values(): assert len(h[0])==len(h[1])


def test_identical_bags_cannot_identify_rows():
    rows=[(p,Counter(x=3),Counter(z=3)) for p in range(1,5) for _ in range(10)]
    m=fit_world(rows,0,"same",False)[0]["LATENT"]
    assert m["unambiguous"]==0
