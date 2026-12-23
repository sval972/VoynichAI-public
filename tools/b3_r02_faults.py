"""Synthetic cross-mask regressions on sealed calls. Run without historical data."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from tools.b3_joint_audit import audit
from tools.b3_joint_grade import grade
from tools.phase1_b3_custody import FAMILIES, arms, store


def fixtures(root):
    calls, joins, assignments = {}, {}, {}
    for work in ("Dante","Manzoni"):
        for truth in (*FAMILIES,"delete"):
            for i in range(10):
                book=sha256(f"{work}/{truth}/{i if truth in ('grille','naibbe','timm','delete') else 0}".encode()).hexdigest()
                assignments[f"{work}/{truth}/{i}"]=dict(hash=book,setting="one")
                for arm,roster in arms(truth,i,work).items():
                    for mask in ("IT","ZL"):
                        for panel in ("full","reduced"):
                            for version in ("joint","original"):
                                for method in ("fixed","fitted"):
                                    ident=str(len(calls))
                                    names={ident+"_"+str(j):f for j,f in enumerate(roster)}
                                    hit={truth} if truth in roster else set()
                                    missing=False
                                    if truth=="grille" and arm=="full" and panel=="full" and i in (
                                        (0,1) if mask=="IT" else (2,3)):
                                        hit=set()
                                    if truth=="naibbe":
                                        if i==0 and arm=="true_absent" and panel=="full":
                                            hit={"plain"}; missing=mask=="ZL"
                                        if i==1 and arm=="true_absent" and panel=="reduced" and mask=="IT":
                                            hit={"plain","grille"}
                                        if arm=="full" and panel=="reduced":
                                            if i==2 and mask=="IT":
                                                hit={truth,"grille"}
                                            if i==3:
                                                hit={"grille"}; missing=mask=="ZL"
                                            if i==4 and mask=="ZL":
                                                missing=True
                                    if truth=="delete" and work=="Dante" and i==0 and panel=="reduced" and mask=="IT":
                                        hit={"timm"}
                                    accepted=sorted(h for h,f in names.items() if f in hit)
                                    ev={h:dict(band=1.,scores=[0. if f in hit else 2.]*5,setting="s") for h,f in names.items()}
                                    call=dict(evidence=ev,accepted=accepted,margin=.5,reason=None,
                                        status="separated" if len(hit)==1 else "tie" if hit else "refusal")
                                    if missing:
                                        call=dict(evidence={},accepted=[],reason="missing query",status="unassessable")
                                    call["model_limits"]=dict(bands={h:1. for h in names},margin=.5)
                                    calls[ident]=call
                                    joins[ident]=dict(work=work,truth=truth,index=i,arm=arm,book=book,
                                        truth_setting="one",candidates=names,settings={h:{"s":"one"} for h in names},
                                        witness=mask,panel=panel,version=version,method=method)
    store(root/"commitment.json",dict(calls=store(root/"calls.json",calls),bridge=store(root/"bridge.json",joins),rows=len(calls)))
    del calls, joins
    report=grade(root)
    # The auditor receives a JSON round trip, including nulls and decimal scores.
    disk=json.loads(json.dumps(report))
    proof=audit(root,disk,dict(assignments=assignments))
    for w in ("IT","ZL"):
        assert report["raw"][f"Dante/grille/{w}/joint/full/fitted"]["counts"]["full"]["correct"]==8
    g=report["combined"]["Dante/grille/joint/fitted"]
    assert g["totals"]["full"]==6 and g["slot_mark"] is False
    n=report["combined"]["Dante/naibbe/joint/fitted"]
    s={(r["i"],r["arm"]):r for r in n["slots"]}
    assert s[0,"true_absent"]["false"] and not s[0,"true_absent"]["supported"]
    assert not s[1,"true_absent"]["refusal"] and s[1,"true_absent"]["reduced"]["IT"]=="contrary"
    assert s[2,"full"]["correct"] and s[2,"full"]["reduced"]["IT"]=="tie"
    assert not s[3,"full"]["correct"] and s[3,"full"]["reduced"]=={"IT":"contrary","ZL":"unassessable"}
    assert s[4,"full"]["correct"] and s[4,"full"]["reduced"]["ZL"]=="unassessable"
    t=report["combined"]["Dante/timm/joint/fitted"]
    assert t["deletion_veto"] and not n["deletion_veto"] and not t["slot_mark"]
    assert report["combined"]["Manzoni/timm/joint/fitted"]["ten_book_mark"] is True
    assert all(x["ten_book_mark"] is None for k,x in report["combined"].items() if not x["primary"] or "/plain/" in k)
    disk["combined"]["Dante/grille/joint/fitted"]["totals"]["full"]=8
    try:
        audit(root,disk,dict(assignments=assignments))
    except AssertionError:
        pass
    else:
        raise AssertionError("incorrectly pooled mask totals passed")
    return dict(**proof, single_mask_correct=[8,8],joint_correct=6, altered_total_rejected=True)


if __name__=="__main__":
    with TemporaryDirectory(dir=".") as tmp:
        print(json.dumps(fixtures(Path(tmp)),sort_keys=True))
