"""Read-only descriptive accounting on authenticated, audited E2405 outputs."""
from collections import Counter
from hashlib import sha256
import json
from math import comb,isclose
from pathlib import Path
from statistics import mean
import sys

WORKS=("nathist_book16.txt","pg227.txt","divina_commedia.txt","pg45334.txt")
FORMS=("Latin prose","Latin verse","Italian verse","Italian prose")


def lower95(k,n):
    if k==0:return 0.
    lo,hi=0.,1.
    for _ in range(60):
        p=(lo+hi)/2
        tail=sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
        if tail<.05:lo=p
        else:hi=p
    return (lo+hi)/2


def reason(call, measures):
    if call is not None:return "called"
    if any(m["limit"] is None or m["distance"] is None for m in measures.values()):
        return "missing support"
    best,runner=sorted((m["distance"],h) for h,m in measures.items())[:2]
    if best[0]>measures[best[1]]["limit"]:return "beyond limit"
    assert runner[0]-best[0]<=.25
    return "lead not above .25"


def decompose(option,method,role):
    observed,ref=option[role],option["reference"]
    field="distance" if role=="held" else "limit"
    expected=option["measures"][method][field]
    if expected is None:return None
    terms={}
    for kind,s in (("repeats",.005),("edits",.02)):
        current=observed[kind]/observed["edges"]
        terms[kind+"_reference"]=abs(current-ref[kind]/ref["edges"])/s
        if method!="edges":
            draws=option["generated"]["char" if method=="char" else "slot"]
            terms[kind+"_model"]=abs(current-draws[kind]/draws["draws"])/s
    if method!="edges":
        for k in (("gain","novel_gain") if method=="slot_gain" else ("char_loss","novel_char")):
            terms[k]=abs(observed[k]-ref[k])/.25
    assert isclose(mean(terms.values())+(.25 if field=="limit" else 0),expected,abs_tol=1e-12,rel_tol=1e-12)
    return terms


def account(base):
    read=lambda name:json.loads((base/name).read_bytes())
    audited=read("audit.json")
    grades=read("a1_custody/grades.json")
    nominations=set(audited["passes_all_views"])
    detail=[]; wrong=[]; terms={}; by_case={}; totals=Counter()
    for view,h in audited["call_digests"].items():
        path=base/f"a1_calls_{view}.json"
        assert sha256(path.read_bytes()).hexdigest()==h
        calls=json.loads(path.read_bytes())
        assert len(calls)==120 and set(calls)=={g["id"] for g in grades}
        for g in grades:
            item=calls[g["id"]]
            fam=g["held"]
            condition="full" if g["drop"] is None else ("true absent" if g["drop"]==fam else "other removed")
            for method,label in item["calls"].items():
                name=g["families"].get(label)
                why=reason(label,{k:o["measures"][method] for k,o in item["options"].items()})
                record=dict(case=g["id"],work=g["book"],source_family=fam,removed=g["drop"],
                            offer=condition,view=view,method=method,called=name,reason=why)
                detail.append(record)
                by_case[g["id"],method,view]=name
                if name and name!=fam:wrong.append(record)
                totals[view,method,fam,condition,why]+=1
                if fam in nominations or nominations.intersection(g["families"].values()):
                    for k,o in item["options"].items():
                        terms["/".join((g["id"],view,method,g["families"][k]))]={
                            field:decompose(o,method,field) for field in ("held","calibration")}
    assert len(detail)==1080 and len(wrong)==len(audited["errors"])
    for r in detail:
        r["primary_ranks_agree"]=by_case[r["case"],r["method"],"primary"]==by_case[r["case"],r["method"],"ranks"]
    return dict(fold_roles=[{role:{"work":WORKS[(i+j)%4],"form":FORMS[(i+j)%4]} for j,role in enumerate(
        ("fit","reference","calibration","query"))} for i in range(4)],tasks=detail,incoming_wrong=wrong,
        counts={"/".join(k):v for k,v in totals.items()},nominated=sorted(nominations),
        confused_nominations=sorted({r["called"] for r in wrong if r["offer"] in ("full","true absent")}&nominations),
        distance_terms=terms,binomial_lower_95_given_four=[lower95(i,4) for i in range(5)])


def fixtures():
    m=lambda a,b:{"distance":a,"limit":b}
    assert reason(None,{"a":m(None,2),"b":m(2,2)})=="missing support"
    assert reason(None,{"a":m(1,.8),"b":m(1,1)})=="beyond limit"
    assert reason(None,{"a":m(1,1),"b":m(1.25,2)})=="lead not above .25"
    assert .472<lower95(4,4)<.474 and .248<lower95(3,4)<.250


if __name__=="__main__":
    fixtures()
    if sys.argv[1:]==["--fixtures"]:
        print("Abstention and interval fixtures passed.")
    elif sys.argv[1:]==["--committed-output"]:
        from tools.phase1_grammar_r02 import release,BASE
        release()
        result=account(BASE)
        raw=(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n").encode()
        path=BASE/"reporting_account.json"
        if path.exists():assert path.read_bytes()==raw
        else:path.write_bytes(raw)
    else:
        raise SystemExit("Choose --fixtures or --committed-output.")
