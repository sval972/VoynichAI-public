"""Diagnose the frozen compact invented run, authenticating each measurement and call."""
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path

from src.statistics.campaign_calibration import FIT,PANELS,scales
from tools.phase1_b3_custody import FAMILIES,schedule,selected_bank,store
from tools.phase1_b3_grades import load_sealed
from tools.phase1_b3_practice import DEST
from tools.phase1_b3_offers import schema,train
from tools.phase1_whole_work_reader import fit

OUT=Path("results/preparation/phase1/b3_support_trace")


def run():
    def read(path):return json.loads(path.read_bytes())
    prep=Path("results/preparation/phase1/whole_work")
    ref=read(prep/"integration_receipt.json")
    folder=DEST/"sealed_synthetic_final"
    assert read(folder/"commitment.json")==ref["pin"]
    calls,joins=load_sealed(folder)
    rows=[r for r in schedule(read(prep/"plan.json")) if r["index"]<(2 if r["stage"]=="reference" else 1)
          and (r["stage"]!="challenge" or r["work"]=="Dante")]
    books={};profiles={}
    for f in (*FAMILIES,"delete"):
        raw=(DEST/(f+"_241395.json")).read_bytes()
        assert sha256(raw).hexdigest()==ref["resources"][f]["profile_sha256"]
        books[f]=json.loads(raw)
        for r in rows:
            if r["family"]==f:profiles[r["sig"]]=books[f]
    by=defaultdict(Counter);cause=Counter();details=[];cache={}
    for k,j in sorted(joins.items()):
        c=calls[k];w=j["witness"];v=j["version"];p=j["panel"];m=j["method"]
        fs=tuple(sorted(j["candidates"].values()));dims=PANELS[p]
        index=(fs,w,v,p,m)
        if index not in cache:
            banks,cal=selected_bank(rows,profiles,m,fs,w,v)
            scale=scales({f:[r for group in b.values() for r in group] for f,b in banks.items()})
            model=train(banks,cal,w,dims)
            cache[index]=banks,cal,scale,model
        banks,cal,scale,model=cache[index]
        root="supported";other=[]; ffirst=None
        if "fault" in model:
            assert c["reason"]==model["fault"]=="unavailable calibration band"
            for f in fs:
                z=cal[f][0];assert schema(z)
                if fit({i:z["statistics"][str(i)] for i in FIT},banks[f],scale) is None:
                    other.append((f,"tied fitting settings"))
                elif 14 not in scale:
                    other.append((f,"pooled scale lacks statistic 14"))
            ffirst,root=other[0]
        elif c["status"]=="unassessable":
            assert c["reason"]=="unresolved setting or missing measurement"
            z=books[j["truth"]]["profiles"][w][v]
            missing=[(i,term) for i,s in enumerate([z["statistics"],*z["omissions"]])
                     for domain in dims for term in domain if s[str(term)] is None]
            assert missing==[(i,14) for i in range(5)]
            root="query lacks statistic 14"
        assert (root!="supported")==(c["status"]=="unassessable")
        cause[root]+=1
        row=dict(id=k,arm=j["arm"],truth=j["truth"],witness=w,version=v,panel=p,method=m,
                 status=c["status"],first=root,first_candidate=ffirst,additional=other)
        details.append(row)
        for dims0 in [("arm",),("witness","version","method"),("version","panel","method"),("version","panel","arm")]:
            by["/".join(row[a] for a in dims0)][root]+=1
    assert len(details)==304 and cause["supported"]==116
    result=dict(calls=ref["pin"]["calls"],bridge=ref["pin"]["bridge"],breakdown=dict(by),
                first_cause=cause,offers=details)
    OUT.mkdir(parents=True,exist_ok=True)
    store(OUT/"diagnosis.json",result)
    print(cause)
    print({a:by[a] for a in ("full","true_absent","wrong_absent","deletion")})


if __name__=="__main__":run()
