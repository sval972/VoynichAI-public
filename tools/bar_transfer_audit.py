"""Independent score reconstruction, usable against packet evidence in isolation."""
from fractions import Fraction
import json
from pathlib import Path
import sys


def verify(rows,record):
    leaves={r["leaf"] for r in rows}
    assert len(rows)==len({r["id"] for r in rows})==record["frames"]
    differences=[r for r in rows if r["local"]!=r["baseline"]]
    assert len(differences)==record["disagreements"]
    assert len({r["leaf"] for r in differences})==record["disagreement_leaves"]
    assert len(leaves)==record["leaves"] and len(leaves)+1==len(record["rows"])
    assert record["missing"]==sum(r["truth"] is None for r in rows)
    bounds=[]
    for omit in [None,*sorted(leaves)]:
        keep=[r for r in rows if r["leaf"]!=omit]
        def proportion(k):
            return Fraction(sum(r[k]==r["truth"] for r in keep),len(keep))
        a,b=proportion("local"),proportion("baseline")
        foil=Fraction()
        for pos in {r["pos"] for r in keep}:
            subset=[r for r in keep if r["pos"]==pos]
            outputs=[r["local"] for r in subset]
            answers=[r["truth"] for r in subset]
            for token in set(outputs):
                foil+=Fraction(outputs.count(token)*answers.count(token),len(subset)*len(keep))
        missing=Fraction(sum(r["truth"] is None for r in keep),len(keep))
        scores=[a,b,foil,a-b,a-foil,missing]
        key="full" if omit is None else str(omit)
        assert scores==list(map(Fraction,record["rows"][key]))
        bounds.append(([a,a-b-missing,a-foil-missing],[a+missing,a-b+missing,a-foil+missing]))
    req=[Fraction(65,100),Fraction(8,100),Fraction(8,100)]
    if len(rows)<60 or len(differences)<20 or record["disagreement_leaves"]<8 or 5*record["missing"]>len(rows):
        verdict="unassessable"
    elif all(min(lo[j] for lo,hi in bounds)>=r for j,r in enumerate(req)):
        verdict="support"
    elif any(max(hi[j] for lo,hi in bounds)<r for j,r in enumerate(req)):
        verdict="clear_failure"
    else:
        verdict="inconclusive"
    assert verdict==record["decision"]
    failed=[s for j,(s,r) in enumerate(zip(("absolute","gain_position","gain_wrong"),req))
            if max(hi[j] for _,hi in bounds)<r]
    assert record["failed_criteria"]==(failed if verdict=="clear_failure" else [])
    return verdict


def audit(folder):
    def read(name):
        return json.loads((folder/(name+".json")).read_bytes())
    result={"development":verify(read("calibration_predictions"),read("calibration_v2"))}
    controls=read("controls_v2")
    adversarial=read("missing_controls")
    for b,rs in read("predictions").items():
        assert all(r["truth"] is None for r in rs)
        result[b]={k:verify([dict(r,truth=r[k]) for r in rs],controls[b][k]) for k in ("local","baseline")}
        result[b]["adversarial_missing"]=verify(adversarial[b],controls[b]["adversarial_missing"])
    if (folder/"graded.json").exists():
        score=read("score")
        vals={b:verify(rs,score["books"][b]) for b,rs in read("graded").items()}
        assert len(vals)==2
        joint=next((v for v in ("clear_failure","unassessable","inconclusive") if v in vals.values()),"support")
        assert joint==score["joint"]
        result["observed"]=dict(books=vals,joint=joint)
    return result


if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),indent=1))
