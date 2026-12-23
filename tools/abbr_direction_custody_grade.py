"""Grade only the single hash-committed blind output against the prior answer commitment."""
import json
from collections import Counter
from tools.abbr_direction_custody import BASE, PRIVATE, digest, dump, immutable

CALLS_SHA256 = "6d7da68fa8c880ed34874d13aedc7222e295a97b2af9b6f0c55d4ee812c45886"

def read_bound(path, expected):
    raw=path.read_bytes()
    if digest(raw)!=expected:
        raise ValueError(f"Digest mismatch: {path}")
    return json.loads(raw)

def result(side, expanded):
    if side is None:
        return "abstain"
    return "expanded" if side == expanded else "shortened"

def main():
    manifest=json.loads((BASE/"custody_commitment.json").read_bytes())
    key=read_bound(PRIVATE/"key.json",manifest["key_sha256"])
    calls=read_bound(BASE/"blind_calls.json",CALLS_SHA256)
    assert set(calls)==set(key["offers"])==set(manifest["offers"])
    rows={}
    for ident,row in calls.items():
        info=key["offers"][ident]
        coll, kind, ex=info["collection"],info["kind"],info["expanded_side"]
        def target(x):
            if kind=="unchanged":
                return "abstain" if x is None else "false_call_on_identical_surfaces"
            return result(x,ex)
        def summarize(rec):
            (a,b)=rec["metrics"] if ex in [0,None] else rec["metrics"][::-1]
            return dict(n=rec["counts"][0]["tokens"],edges=rec["counts"][0]["edges"],
                        internal_pairs=[a["internal"] for a in rec["counts"]],
                        delta_expanded_minus_other=[x-y for x,y in zip(a,b)],
                        adequate=rec["adequate"],called=target(rec["call"]),
                        descriptive=target(rec["descriptive"]))
        stats={budget:summarize(v) for budget,v in row["budgets"].items()}
        family={g:summarize(row["families"][handle]) for g,handle in info["groups"].items()}
        primary=row["budgets"]["20000"]
        rows.setdefault(coll,{})[kind]=dict(id=ident,expanded_side=ex,call=row["call"],
            called=target(row["call"]), false_admission=(kind!="true" and row["call"] is not None),
            primary_metrics=primary["metrics"],budgets=stats,families=family,
            family_adequate_calls=Counter(v["called"] for v in family.values() if v["adequate"]),
            family_descriptive=Counter(v["descriptive"] for v in family.values()),
            equal_internal_pair_calls=Counter(target(v["direction"]) for v in primary["equal_pair_sensitivity"]))
    report=dict(prediction_sha256=CALLS_SHA256,answer_key_sha256=manifest["key_sha256"],
                support=key["support"], results=rows)
    immutable(BASE/"direction_grade.json",dump(report))
    for c,rs in rows.items():
        for k,r in rs.items():
            print(c,k,r["called"],"truth EX=",r["expanded_side"],"call=",r["call"],
                  [tuple(round(a,5) for a in v["delta_expanded_minus_other"]) for v in r["budgets"].values()],
                  [v["called"] for v in r["budgets"].values()],
                  r["family_adequate_calls"],r["equal_internal_pair_calls"])

if __name__=="__main__":
    main()
