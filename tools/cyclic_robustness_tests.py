"""Synthetic integrity checks; brute force does not consume any native inventories."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic
import json

from tools.audit_cyclic_exception_cost import exhaustive_cost
from tools.cyclic_robustness import all_options, produce, save
from tools.cyclic_robustness_audit import alternatives, audit
from tools.cyclic_robustness_benchmark import OUT, invoke
from tools.cyclic_robustness_compare import tighten
from tools.cyclic_robustness import stamp


def fails(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError("tampering was accepted")


def test():
    OUT.mkdir(parents=True,exist_ok=True)
    cases=optcount=0
    for letters in product("abc",repeat=4):
        for cut in (1,3):
            rows=["".join(letters[:cut]),"".join(letters[cut:])]
            for ghost in (False,True):
                _,options=all_options(rows,ghost,lambda:None)
                independently=list(alternatives(rows,ghost,lambda:None))
                assert [(g,d,r) for g,o,d,r in options]==independently
                optcount+=len(options)
                cases+=1
                with TemporaryDirectory(dir=OUT) as tmp:
                    produce(rows,ghost,tmp)
                    bounds=audit(rows,ghost,tmp)
                exact=exhaustive_cost(rows,invisible=ghost)["cost"]
                if exact is not None:
                    assert not bounds["impossible"] and bounds["lower"]<=exact
                    assert bounds["upper"] is None or exact<=bounds["upper"]
                else:
                    assert bounds["upper"] is None
    cutoff=monotonic()+60
    with TemporaryDirectory(dir=OUT) as tmp:
        p=Path(tmp)
        rows=["aab"]*3
        assert invoke(rows,True,p,"producer",cutoff,pulse_limit=0)["status"]=="cap"
        assert not (p/"upper.json").exists() and (p/"base.json").exists()
        assert invoke(rows,True,p,"auditor",cutoff)["status"]=="complete"
        conservative=json.loads((p/"verified.json").read_bytes())
        assert conservative["upper"] is None and conservative["lower"]==0 and not conservative["impossible"]
    with TemporaryDirectory(dir=OUT) as tmp:
        p=Path(tmp)
        rows=["aab","aab","aab"]
        invoke(rows,False,p,"producer",cutoff)
        assert invoke(rows,False,p,"auditor",cutoff,pulse_limit=1)["status"]=="cap"
        partial=json.loads((p/"verified.json").read_bytes())
        assert partial["upper"] is not None and partial["lower"]==0
        verified=audit(rows,False,p)
        assert verified["lower"]==verified["upper"]==3
        assert invoke(rows,False,p,"auditor",cutoff,pulse_limit=0)["status"]=="cap"
        assert json.loads((p/"verified.json").read_bytes())==verified
        fails(lambda:audit(["aba","aba","aba"],False,p))
        fails(lambda:audit(rows,True,p))
        fails(lambda:produce(rows,False,p))
        upper=json.loads((p/"upper.json").read_bytes())
        upper["witness"]["deleted"][0]=[0,99]
        save(p/"upper.json",upper)
        fails(lambda:audit(rows,False,p))
    with TemporaryDirectory(dir=OUT) as tmp:
        rows=["aaaaaaaa","bbbbbbbb"]
        produce(rows,True,tmp)
        assert audit(rows,True,tmp)["impossible"]
        p=Path(tmp)/"impossible.json"
        proof=json.loads(p.read_bytes())
        proof["prices"]=[0,0]
        save(p,proof)
        (Path(tmp)/"verified.json").unlink()
        fails(lambda:audit(rows,True,tmp))
    # With two one-sign stretches, only the private-partner scope can meet half.
    rows=["aa","aa"]
    with TemporaryDirectory(dir=OUT) as a, TemporaryDirectory(dir=OUT) as b:
        produce(rows,False,a)
        produce(rows,True,b)
        strict,relaxed=audit(rows,False,a),audit(rows,True,b)
        bounds=tighten(rows,strict,relaxed)
        assert bounds[0]["impossible"] and not bounds[1]["impossible"] and bounds[1]["upper"]==2
        fails(lambda:tighten(["aaa","a"],strict,relaxed))
        fails(lambda:tighten(rows,relaxed,strict))
    # Independently certified floor/ceiling can also improve each scope numerically.
    fake=dict(n=4,target=2,impossible=False)
    strict=dict(fake,binding=stamp(rows,False),lower=0,upper=2)
    relaxed=dict(fake,binding=stamp(rows,True),lower=1,upper=None)
    joined=tighten(rows,strict,relaxed)
    assert joined[0]["lower_from_ghost"] and joined[1]["upper_from_observable"]
    fails(lambda:tighten(rows,strict,{**relaxed,"impossible":True}))
    result=dict(brute_force_cases=cases,independent_oriented_options=optcount,
                checks=["producer and auditor caps","monotone partials","wrong rows/scope",
                        "forbidden rerun","substituted upper","invalid capacity prices"])
    save(OUT/"small_tests.json",result)
    return result


if __name__=="__main__":
    print(test())
