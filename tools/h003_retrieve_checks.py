"""Invented tests or aggregate-only arithmetic checks. Never open a historical offer."""
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations
from pathlib import Path
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parent))
from h003_retrieve import solve, predict, slice_side, bind, OUT, ROOT, METHODS
from h003_retrieve_grade import score, align, contrasts, verified


def brute(x, train):
    def link(a,b):
        matches = []
        if len(a) > 1 and len(b)-len(a) in (1,2,3):
            for i,c in enumerate(a):
                t = b[i:i+len(b)-len(a)+1]
                if a[:i]+t+a[i+1:] == b:
                    matches.append(((c,t),(a[:i],a[i+1:])))
        return matches[0] if len(matches)==1 else None
    pairs = {link(u,v) for u,v in product(train,repeat=2)}-{None}
    pool = {y:link(x,y) for y in set(train) if link(x,y)}
    enough = [y for y,(r,f) in pool.items() if sum(p == r and t != f for p,t in pairs) >= 2]
    common = [y for y in pool if all(train.count(y) >= train.count(z) for z in pool)]
    def only(seq):
        return list(seq)[0] if len(seq)==1 else None
    return (x not in train,len(pool),len(enough),only(enough),only(pool),only(common),None)


def fixtures():
    good, bad = "a"*20, "b"*20
    def part(first):
        return dict(runs=[dict(group=bad,words=["excluded"]),dict(group=good,words=first)])
    for i in (0,1):
        sides = [part([[1,2]]),part(["opposite"])]
        data = json.dumps(dict(id="fixture",sides=sides[::1-2*i]),separators=(",",":")).encode()+b"\n"
        data = data.replace(b'["excluded"]',b'invalid').replace(b'["opposite"]',b'invalid')
        assert slice_side(data,"fixture",{good.encode():0},i)==[(0,((1,2),))]
        for allowed, side in [(bad,i),(good,1-i)]:
            try:
                slice_side(data,"fixture",{allowed.encode():0},side)
            except ValueError:
                continue
            raise AssertionError
    q=(5,1)
    base=[(3,1),(3,2,2),(4,1),(4,2,2),(5,2,2),(5,3,3)]
    expected=(True,2,1,(5,2,2),None,None,None)
    assert solve(base,[q]) == [expected]
    for p in permutations(range(1,6)):
        def rename(w):
            return tuple(p[k-1] for k in w)
        assert solve([rename(x) for x in base],[rename(q)])[0] == (
            True,2,1,rename((5,2,2)),None,None,None)
    assert solve(base+[base[-1]], [q])[0][5] == base[-1]
    assert solve(base+[(3,3,3),(4,3,3)], [q])[0][2:4] == (2,None)
    assert solve([q,base[4]]*10+base[:2], [q])[0][2]==0
    assert solve([(1,1,1)],[(1,1)])[0][1]==0
    vocab=[(1,1),(1,2),(2,1),(1,2,2),(2,1,2),(1,2,2,1),(1,2,2,2,1)]
    for mult in product(range(3),repeat=len(vocab)):
        train=[x for x,n in zip(vocab,mult) for _ in range(n)]
        assert solve(train,vocab)==[brute(x,train) for x in vocab]
    runs=[(0,(q,)),(1,tuple(base)),(0,(q,base[-1]))]
    predicted=predict(runs)
    assert predicted[0]==predicted[-2]==expected
    assert predicted[1:-2]==solve([q,q,base[-1]],base)
    assert bind(runs,predicted)!=bind(runs,predicted[::-1])
    try:
        align(runs, runs[::-1], predicted)
    except ValueError:
        pass
    else:
        raise AssertionError
    edited=[(0, (base[4],)), (1,tuple(base[:4]+[q,base[-1]])),(0,(q,base[-1]))]
    stats=score(align(runs,edited,predicted))
    for scope in stats.values():
        t=scope["total"]["frames"]
        assert t["C"]==t["F"]==t["no_unmodified"]==1 and t["net"]==0
    cases=[dict(words=5,**{m:dict(net=int(m=="frames")) for m in METHODS}) for _ in range(3)]
    assert contrasts(cases)["passes"]
    cases[0]["sole"]["net"]=2
    assert not contrasts(cases)["passes"]  # omission produces a tie
    print("OK: both sides and excluded groups, 2187 multisets, 120 renamings, group and grade checks")


def audit(checksum):
    prior=verified(ROOT/"results/preparation/phase1/written_frames/counts.json",
                   "eec8689a5fe869e5c651c614017233499959a8ee56e1e4a9e0261a6f54c06db8")
    result=verified(OUT/"grade.json",checksum)
    seal=verified(OUT/"seal.json",result["parent"])
    assert set(prior)==set(result["collections"])==set(seal["collections"])
    passed=[]
    for name, record in result["collections"].items():
        ref=prior[name]
        allrows=record["all"]["groups"]
        assert len(allrows)==len(record["unseen"]["groups"])==len(ref["leave_one_group_out"])
        for r,s,b in zip(allrows,record["unseen"]["groups"],ref["leave_one_group_out"],strict=True):
            assert (r["words"],r["changed"])==(b["own_words"],b["own_changed"])
            assert r["frames"]["C"]-r["frames"]["no_unmodified"] <= b["own_supported"]
            assert 0<=s["changed"]<=r["changed"] and 0<=s["words"]-s["changed"]<=r["words"]-r["changed"]
        for scope in ("all","unseen"):
            total=record[scope]["total"]
            groups=record[scope]["groups"]
            for key in ("words","changed"):
                assert sum(r[key] for r in groups)==total[key]
                if scope=="all":
                    assert total[key]==ref["all_fit"][key]
            for key in ("candidates","supported"):
                assert [sum(v) for v in zip(*(r[key] for r in groups))]==total[key]
            for m in METHODS:
                for k,n in total[m].items():
                    assert n==sum(r[m][k] for r in groups)
            for r in groups+[total]:
                size=r["words"]
                assert size==sum(r["candidates"])==sum(r["supported"])
                assert r["sole"]["no"]==size-r["candidates"][1]
                assert r["frames"]["no"]==size-r["supported"][1]
                assert r["copy"]["no"]==size
                for m in METHODS:
                    t=r[m]
                    assert t["net"]==2*t["C"]+t["no"]-size
                    assert t["C"]+t["W"]+t["F"]+t["no"]==size
                    assert 0<=t["no_unmodified"]<=t["C"]<=t["C"]+t["W"]<=r["changed"]
                    assert 0<=t["F"]<=size-r["changed"]
        d=record["decision"]
        good=sum(r["frames"]["net"]>0 for r in allrows)
        assert d["positive_groups"]==good
        wins=good>=2
        for omit in [None]+list(range(len(allrows))):
            rows=[g for i,g in enumerate(allrows) if i!=omit]
            means={m:sum(F(2*g[m]["C"]+g[m]["no"],g["words"]) for g in rows)/len(rows)-1
                   for m in METHODS}
            if omit is None:
                assert all(F(d["mean"][m])==means[m] for m in METHODS)
            for m in METHODS[1:]:
                c=d["differences"][m]
                assert means["frames"]-means[m]==F(c["average"] if omit is None else c["omit"][omit])
                wins &= means["frames"]>means[m]
        assert wins==d["passes"]
        passed.append(wins)
    assert all(passed)==result["passes"]
    print("OK: denominators, support ceiling, classifications, exact means, all omissions and decision")


if __name__=="__main__":
    assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
    if sys.argv[1:]==["fixtures"]:
        fixtures()
    else:
        assert len(sys.argv)==3 and sys.argv[1]=="audit"
        audit(sys.argv[2])
