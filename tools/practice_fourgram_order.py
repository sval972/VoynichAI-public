"""Single historical practice diagnostic conditional on exact trigram event counts."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations, product
import json
from math import perm
from pathlib import Path
from random import Random
from time import process_time

import numpy as np

from src.statistics.local_typeclass import LocalTypeclass
from tools import phase1_lock_calibration as c
from tools.actual_geometry_sign_practice import law


OUT = Path("results/preparation/fourgram_order_practice.json")
TOL = 1e-10
DRAWS = 999
PINS = dict(reference="cff27136a2b71f06218851dbdfa5dc8a7c75c2018f7dd7f99a683eebc128999c",
            prefix="824e5734242f43fdfb3c62b6edc857673b2fb541ca8ee5fa77920b91933b1e33",
            second="457a28be90c9d2b190d18cb85497c93a4b53115e2238cbad076c35dd5819a635")


def signature(s):
    return s[:2], s[-2:], tuple(sorted(Counter(zip(s, s[1:], s[2:])).items()))


def models(chunks, alphabet=26):
    chunks = [np.asarray(s, dtype=int) for s in chunks]
    tri = law(chunks, alphabet)[2]
    counts = np.zeros((alphabet,) * 4)
    for v in chunks:
        np.add.at(counts, (v[:-3], v[1:-2], v[2:-1], v[3:]), 1)
    four = (counts + 8 * tri[None, :, :, :]) / (counts.sum(axis=-1, keepdims=True) + 8)
    assert np.max(abs(four.sum(axis=-1) - 1)) < 1e-14
    return np.log(tri), np.log(four)


def key_options(raw, key, seen):
    unseen = sorted(set(raw) - set(seen))
    spare = sorted(set(range(len(key))) - {key[i] for i in seen})
    if perm(len(spare), len(unseen)) > 256:
        raise RuntimeError("completion cap")
    rows = []
    for images in permutations(spare, len(unseen)):
        row = list(key)
        for i, x in zip(unseen, images, strict=True):
            row[i] = x
        rows.append(row)
    return np.asarray(rows)


def scores(raw, keys, model):
    t, f = model
    r = keys[:,raw]
    three = t[r[:,:-2], r[:,1:-1], r[:,2:]]
    four = f[r[:,:-3], r[:,1:-2], r[:,2:-1], r[:,3:]]
    def integrate(v):
        return float(np.logaddexp.reduce(v) - np.log(len(keys)))
    return integrate(three.sum(axis=1)), integrate(three[:,0] + four.sum(axis=1))


def fixtures():
    # Enumerate all binary strings, then all local edge lists independently.
    # Wilson's last exits are uniformly labelled arborescences since the
    # product of reciprocal outgoing degrees is constant over such trees.
    groups = defaultdict(set)
    for n in range(3,8):
        for chars in product("ab",repeat=n):
            s = "".join(chars)
            groups[signature(s)].add(s)
    for members in groups.values():
        g = LocalTypeclass(min(members))
        hist = Counter()
        for orders in product(*(permutations(es) for es in g.out)):
            # A dead-end before the last step is an invalid last-exit tree.
            try:
                s, _ = g.spell(orders)
            except IndexError:
                continue
            hist[s] += 1
        assert set(hist) == members and set(hist.values()) == {g.lifts}
        assert g.size == len(members) and g.sample(Random(78))["line"] in members
    model = models([[0,1,2,1,1,0,1], [1,1,0,0]], 3)
    mass = 0.
    for tail in product(range(3), repeat=2):
        v = np.array((1,0,*tail))
        keys = key_options(v, (0,1,2), [0])
        expected = 0.
        for k in ((0,1,2), (0,2,1)):
            a,b,x,y = [k[t] for t in v]
            expected += np.exp(model[0][a,b,x] + model[1][a,b,x,y])/2
        assert abs(np.exp(scores(v,keys,model)[1])-expected)<1e-14
        mass += expected
    assert abs(mass-1)<1e-14


def one(raw, models_and_keys, seed, started):
    original = "".join(chr(65+i) for i in raw)
    g = LocalTypeclass(original)
    rng = Random(seed)
    base = np.array([scores(raw,k,m) for m,k in models_and_keys])
    draws = []
    distinct = set()
    unchanged = 0
    for _ in range(DRAWS):
        if process_time()-started > 240:
            raise RuntimeError("240 CPU second cap")
        s = g.sample(rng)["line"]
        assert signature(s)==signature(original)
        r = np.frombuffer(s.encode("ascii"), dtype=np.uint8)-65
        z = np.array([scores(r,k,m) for m,k in models_and_keys])
        assert np.max(abs(z[:,0]-base[:,0])) < TOL
        draws.append(base[:,1]-z[:,1])
        distinct.add(s)
        unchanged += int(s==original)
    d = np.array(draws)
    measures = np.column_stack((d, d[:,0]-d[:,1], d[:,0]-d[:,2]))
    return dict(size=g.size, distinct=len(distinct), unchanged=unchanged,
                completions=[len(k) for _,k in models_and_keys], original=base[:,1].tolist(),
                means=measures.mean(axis=0).tolist(), mcse=(measures.std(axis=0,ddof=1)/np.sqrt(DRAWS)).tolist(),
                ties=(abs(d)<=TOL).sum(axis=0).tolist(), nonconstant=bool(np.ptp(d[:,0])>TOL))


def main():
    started=process_time()
    fixtures()
    seals=c.load(c.OUT/"practice.json")["sealed"]
    data={}
    for name,pin in {**PINS,**{n:seals[n] for n in ("locks","calls")}}.items():
        raw=(c.BOX/(name+".json")).read_bytes()
        assert sha256(raw).hexdigest()==pin
        data[name]=json.loads(raw)
    refs={m:models([c.array(s) for t in triples[:12] for s in t]) for m,triples in data["reference"].items()}
    cases={}
    for author,m in (("Guizot","F"),("Sallust","L")):
        rows=[]
        for i in range(4):
            h=c.key(["query",author,i,"full"])[:24]
            lock=data["locks"][h]
            suffix=data["second"][h]
            prefix=data["prefix"][h][1]
            assert len(suffix)==144 and len(prefix)==480 and data["calls"][h][0]==m
            pairs=[(refs[j],key_options(suffix,lock["options"][j][0][0],lock["seen"]))
                   for j in (m, "F" if m=="L" else "L")]
            pairs.append((models([prefix]),np.arange(26)[None,:]))
            rows.append(one(suffix,pairs,f"dec12/order-four/v1/{author}/{i}",started))
        full=np.array([r["means"] for r in rows])
        totals=[full.sum(axis=0),*(np.delete(full,i,axis=0).sum(axis=0) for i in range(4))]
        passed=sum(r["nonconstant"] for r in rows)>=3 and all(min(a[[0,3,4]])>TOL for a in totals)
        cases[author]=dict(rows=rows, totals=[a.tolist() for a in totals],passed=bool(passed))
    result=dict(authors=cases, draws=DRAWS, cpu=process_time()-started,
                columns=["own","other","prefix","own_minus_other","own_minus_prefix"])
    with OUT.open("x") as f:
        json.dump(result,f,indent=1)
    print([(a,v["passed"]) for a,v in cases.items()],result["cpu"])


if __name__=="__main__":
    main()
