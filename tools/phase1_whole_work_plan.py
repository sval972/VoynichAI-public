"""Freeze role, work, stage and cost commitments. No historical fingerprint enters."""
import json
from hashlib import sha256
from pathlib import Path
from tools.phase1_latin_capacity import geometry, MODES

BASE=Path("results/preparation/phase1")
OUT=BASE/"whole_work"


def main():
    raw=(OUT/"geometry.json").read_bytes()
    assert sha256(raw).hexdigest()=="ad97ab1ca42525caee7cb20334eee02704d4acb824bf0fc9fb43a67052661802"
    data=json.loads(raw)
    old=json.loads((BASE/"full_cost/planning.json").read_bytes())
    roles={"Virgil":"reference","Vitruvius":"band","Dante":"challenge","Manzoni":"challenge"}
    draws={}
    for work,stage in roles.items():
        rows=data[work]
        assert rows["pages"]==152 and rows["rows"]==len(geometry())==3360
        windows=rows["windows"]
        for j,r in enumerate(windows):
            assert r["stop"]-r["start"]==max(r["used"].values())
            if j:
                prev=windows[j-1]
                assert r["run"]>prev["run"] or (r["run"]==prev["run"] and r["start"]>=prev["stop"])
            if work!="Vitruvius":
                lo,hi=r["source_half_open"]
                assert rows["reserved_half_open"][0]<=lo<hi<=rows["reserved_half_open"][1]
        for mode in MODES:
            for w,need in (("IT",1777),("ZL",777)):
                q=rows["support"][mode][w]
                assert q["lines"]>=need and q["groups"]>=12 and q["openings"]>=60 and q["opening_groups"]>=12
                for om in rows["omissions"]:
                    kept=om[mode][w]
                    assert kept["groups"]>=12 and kept["openings"]>=60 and kept["opening_groups"]>=12
        fold=int(work=="Manzoni")
        draws[work]=[r["seed"] for r in old["planned_seeds"] if r["fold"]==fold and r["stage"]==stage]
    assert [len(v) for v in draws.values()]==[12,6,10,10]
    flat=sum(draws.values(),[])
    assert len(set(flat))==len({1+s%9999 for s in flat})==38
    counts={f:n+10 for f,n in old["distinct_books_per_family_rotation"].items()}
    assert sum(counts.values())==276
    caps={f:(1113 if f=="delete" else 1533) for f in counts}
    output=dict(roles=roles,stage_seeds=draws,distinct_book_ceilings=counts,
                cpu_seconds=caps,total_cpu_seconds=sum(caps.values()),max_mib_per_process=512,
                max_stored_mib_per_family=128,admission_digest=sha256(raw).hexdigest(),
                source_free=["grille","timm"],capacity_only=True)
    p=OUT/"plan.json"
    raw=(json.dumps(output,sort_keys=True,indent=2)+"\n").encode()
    if p.exists():assert p.read_bytes()==raw
    else:p.write_bytes(raw)
    print(counts,sum(caps.values()),sha256(raw).hexdigest())


if __name__=="__main__":main()
