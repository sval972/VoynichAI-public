"""Read-only descriptive tables for r02 conditions 2 and 3, after independent disk audit."""
from collections import Counter
import json
from pathlib import Path
import sys

QUALIFY={"unassessable":"robustness to removing 19–25 could not be assessed",
         "tie":"lead depends on the omitted statistics (19–25)"}


def tables(scored):
    raw={}
    for key,cell in scored["raw"].items():
        work,truth,w,ver,panel,method=key.split("/")
        if ver=="joint" and method=="fitted":
            for s in cell["slots"]:
                raw[work,truth,w,panel,s["i"],s["arm"]]=s
    marks={k:v for k,v in scored["combined"].items() if v["ten_book_mark"] is not None}
    assert len(marks)==6
    output={}
    for k,cell in marks.items():
        work,family,_,_=k.split("/")
        omitted=[s for s in cell["slots"] if s["arm"]=="true_absent"]
        roster=omitted[0]["offered"]
        assert len(roster)==5 and all(s["offered"]==roster for s in omitted)
        other=[]
        for truth in roster:
            candidates=scored["combined"][f"{work}/{truth}/joint/fitted"]["slots"]
            for s in candidates:
                if s["arm"]=="wrong_absent" and s["offered"]==roster:
                    full={w:raw[work,truth,w,"full",s["i"],"wrong_absent"]["status"] for w in ("IT","ZL")}
                    other.append(dict(truth=truth,full_mask_status=full,**s))
        assert len(other)==10 and set(Counter(s["truth"] for s in other).values())=={2}
        flags={flag for s in cell["slots"] if s["refusal"] or s["correct"] for flag in s["reduced"].values()}
        out=dict(mark=cell["ten_book_mark"],slot_mark=cell["slot_mark"],roster=roster,
                 qualifications=[label for flag,label in QUALIFY.items() if flag in flags],
                 true_omissions=omitted,other_present_on_identical_roster=other)
        if family in ("grille","timm"):
            deletion=[]
            for decwork in ("Dante","Manzoni"):
                slots=scored["deletion"][f"{decwork}/joint/fitted"]
                for s in slots:
                    calls={}
                    for w in ("IT","ZL"):
                        for p in ("full","reduced"):
                            rec=raw[decwork,"delete",w,p,s["i"],"deletion"]
                            calls[w+"/"+p]=dict(status=rec["status"],admitted=family in rec["accepted"],
                                                recipients=rec["accepted"])
                    deletion.append(dict(work=decwork,slot=s["i"],calls=calls,book=s["book"],
                        calibrated_reduced=family in s["reduced_admitted"],missing=family in s["missing_for"]))
            assert len(deletion)==20
            out["deletion_on_both_source_works"]=deletion
        output[k]=out
    return output


if __name__=="__main__":
    root=Path(sys.argv[1])
    audit=json.loads((root/"audited.json").read_bytes())
    assert audit["verified"] and audit["offers"]==6080
    print(json.dumps(tables(json.loads((root/"scored.json").read_bytes())),sort_keys=True))
