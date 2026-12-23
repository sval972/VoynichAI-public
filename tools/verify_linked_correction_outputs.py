"""Compare only original and corrected result files; no corpus admission."""
from collections import Counter
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/"results"
OUT=ROOT/"EVA_LINKED_CORRECTION_20261123"


def read(p):
    return json.loads(p.read_bytes())


def numeric_delta(a,b):
    if isinstance(a,dict):
        assert a.keys()==b.keys()
        return max((numeric_delta(v,b[k]) for k,v in a.items()),default=0)
    if isinstance(a,list):
        assert len(a)==len(b)
        return max((numeric_delta(x,y) for x,y in zip(a,b)),default=0)
    if isinstance(a,float):
        return abs(a-b)
    assert a==b
    return 0


def main():
    comparisons={}
    for view in ("ZL","IT","AGREE","FSG"):
        if view!="FSG":
            comparisons[f"E2343_{view}"]=(f"E2343/producer_{view}.json",f"E2343_44_{view}")
        comparisons[f"E2344_{view}"]=(f"E2344/producer_{view}.json",f"E2343_44_{view}")
        for scope in ("common","all"):
            comparisons[f"E2345_{view}_{scope}"]=(f"E2345/producer_{view}_{scope}.json",f"E2345_{view}_{scope}")
        if view!="AGREE":
            for suffix in ("","_margins"):
                comparisons[f"E2346_{view}{suffix}"]=(f"E2346/producer_{view}{suffix}.json",f"E2346_{view}{suffix}")
    comparisons["E2344_common"]=("E2344/producer_common.json","E2344_shared")
    equality={}
    for key,(old,new) in comparisons.items():
        data=(OUT/("producer_"+new+".json")).read_bytes()
        equality[key]=dict(original_bytes_equal=data==(ROOT/old).read_bytes(),
                           maximum_numeric_audit_delta=numeric_delta(json.loads(data),read(OUT/("auditor_"+new+".json"))))
        assert equality[key]["maximum_numeric_audit_delta"]<=1e-6
    turns=read(OUT/"producer_E2340.json")
    assert turns==read(OUT/"auditor_E2340.json")
    assert turns["combined"]==read(ROOT/"E2340/producer_envelope.json")
    changes={}
    for view,panels in turns["individual"].items():
        prior=read(ROOT/f"E2340/producer_{view}.json")
        for category,new in panels.items():
            old=prior[category]
            changes[view+"_"+category]=dict(old_counts=old["counts"],new_counts=new["counts"],
                competitive=[old["competitive"],new["competitive"]],excess=[old["excess"],new["excess"]],
                changed=[dict(turn=[a["a"],a["b"]],old_outcome=a["observed"],new_outcome=b["observed"],
                              known_foils=[a["known_foils"],b["known_foils"]])
                         for a,b in zip(old["events"],new["events"],strict=True) if a!=b])
    e=read(OUT/"producer_eligibility.json")
    assert e==read(OUT/"auditor_eligibility.json")
    roles=Counter(x[2] for x in e["formerly_readable"])
    assert set(roles).isdisjoint({"P0","P1"})
    passes={}
    for phase in ("producer","auditor"):
        journal=(OUT/(phase+"_passes.jsonl")).read_bytes().splitlines()
        receipt=read(OUT/(phase+"_receipt.json"))
        assert len(journal)==len(set(journal))==3
        passes[phase]=dict(receipt=receipt,admissions=len(journal))
    report=dict(comparisons=equality,page_turns=changes,combined_envelope_equal=True,dispositions=dict(roles),passes=passes)
    target=OUT/"output_comparison.json"
    payload=json.dumps(report,sort_keys=True,indent=2,allow_nan=False).encode()+b"\n"
    if target.exists():assert target.read_bytes()==payload
    else:
        with target.open("xb") as f:f.write(payload)
    print("Compared",len(equality),"original products;",sum(x["original_bytes_equal"] for x in equality.values()),"byte-identical.")
    for k,p in changes.items():
        print(k,p["old_counts"]["either"],p["new_counts"]["either"],p["competitive"],[(r["turn"],r["known_foils"]) for r in p["changed"]])


if __name__=="__main__":
    main()
