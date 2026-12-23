"""Independent R02 replay from the two byte commitments and disk-scored report."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isfinite

FAMILIES = frozenset(("abbreviate","coordinate","grille","naibbe","plain","timm"))


def audit(folder, report, inventory):
    def load(file):
        return json.loads((folder/file).read_bytes())
    seal = load("commitment.json")
    for field in ("calls","bridge"):
        assert sha256((folder/(field+".json")).read_bytes()).hexdigest() == seal[field]
    calls, joins = load("calls.json"), load("bridge.json")
    assert calls.keys() == joins.keys() and len(calls) == seal["rows"] == 6080
    slots, models = {}, {}
    assessed_models = set()
    for key, bridge in joins.items():
        call = calls[key]
        wr, family, mask, version, panel, reader = (bridge[k] for k in ("work","truth","witness","version","panel","method"))
        arm, i = bridge["arm"], bridge["index"]
        names = bridge["candidates"]
        offered = frozenset(names.values())
        assert len(names) == len(offered)
        if arm in ("deletion","full"):
            assert offered == FAMILIES
        elif arm == "true_absent":
            assert offered == FAMILIES-{family}
        else:
            rivals = sorted(FAMILIES-{family})
            omit = rivals[(i + sorted(FAMILIES).index(family) + (wr=="Manzoni"))%5]
            assert arm == "wrong_absent" and offered == FAMILIES-{omit}
        bk = inventory["assignments"][f"{wr}/{family}/{i}"]
        assert bk["hash"] == bridge["book"] and bk["setting"] == bridge["truth_setting"]
        ev = call["evidence"]
        mk = (offered,mask,panel,version,reader)
        binding = call["model_limits"]
        if "fault" in binding:
            assert set(binding)=={"fault"} and not ev
            limits=("unavailable",binding["fault"])
        else:
            assert set(binding["bands"])==set(names) and binding["margin"]>=.1
            limits=(binding["margin"],{names[h]:x for h,x in binding["bands"].items()})
            assert all(isfinite(x) for x in [limits[0],*limits[1].values()])
        assert models.setdefault(mk,limits)==limits
        t = next((h for h,f in names.items() if f==family),None)
        align = "unassessable"
        if ev:
            assert set(ev) == set(names) and call["reason"] is None
            margin = call["margin"]
            assert margin >= .1 and isfinite(margin)
            for h, evidence in ev.items():
                assert evidence["setting"] in bridge["settings"][h]
                assert len(evidence["scores"]) == 5 and all(isfinite(x) and x >= 0 for x in [*evidence["scores"],evidence["band"]])
            assert limits == (margin,{names[h]:e["band"] for h,e in ev.items()})
            assessed_models.add(mk)
            adequate = {h for h,r in ev.items() if all(x<=r["band"] for x in r["scores"])}
            wins = {(h,j) for h,a in ev.items() for j,b in ev.items() if h!=j and
                    min(y-x for x,y in zip(a["scores"],b["scores"],strict=True))>margin}
            leaders = {h for h in adequate if all((h,j) in wins for j in ev if j!=h)}
            possible = {h for h in adequate if not any(j==h for _,j in wins)}
            accepted = leaders or (possible if len(possible)>1 else set())
            status = "separated" if leaders else "tie" if accepted else "refusal"
            if t is not None:
                align = ("contrary" if t not in possible else "retained" if t in leaders else "tie")
        else:
            accepted, status = set(), "unassessable"
            assert call["reason"]
        assert sorted(accepted)==sorted(call["accepted"]) and call["status"]==status
        chosen = sorted(names[a] for a in accepted)
        grade = ("correct" if chosen==[family] else "wrong") if status=="separated" else status
        fields = dict(i=i,arm=arm,book=bridge["book"],offered=sorted(offered),accepted=chosen,status=grade,
            represented=t is not None and bridge["truth_setting"] in bridge["settings"][t].values(),
            truth_setting=bridge["truth_setting"],sensitivity=align,
            selected=bridge["settings"][t][ev[t]["setting"]] if t in ev else None)
        idx = wr,family,version,reader,i,arm,mask,panel
        assert idx not in slots
        slots[idx] = fields
    assert len(report["raw"]) == 224
    calibrations = {}
    for name, cell in report["raw"].items():
        wr,fam,w,v,p,m = name.split("/")
        arms = ["deletion"] if fam=="delete" else ["full","true_absent","wrong_absent"]
        arr = [slots[wr,fam,v,m,i,a,w,p] for i in range(10) for a in sorted(arms)]
        assert cell["slots"]==arr
        counts={a:Counter(x["status"] for x in arr if x["arm"]==a) for a in arms}
        assert counts==cell["counts"]
        assert cell["halves"]=={a:{part:Counter(x["status"] for x in arr if x["arm"]==a and (x["i"]<5)==first)
                                    for first,part in ((True,"default"),(False,"alternate"))} for a in arms}
        assert cell["represented_setting_calls"]==Counter("correct" if x["truth_setting"]==x["selected"] else "wrong"
            for x in arr if x["represented"] and x["selected"] is not None)
        if fam!="delete" and p=="reduced":
            a=counts["true_absent"]; right=counts["full"]["correct"]; err=a["tie"]+a["wrong"]
            supported=10-a["unassessable"]
            calibrations["/".join((wr,fam,w,v,m))]=dict(correct=right,false=err,supported=supported,
                passed=right>=8 and err<=1 and supported==10)
        if m=="fitted":
            moves=defaultdict(Counter); triplets=defaultdict(Counter)
            for idx in arr:
                i,a=idx["i"],idx["arm"]
                prev=slots[wr,fam,v,"fixed",i,a,w,p]
                assert prev["book"]==idx["book"] and prev["offered"]==idx["offered"]
                moves[a][prev["status"]+" to "+idx["status"]]+=1
                if a=="full":
                    for meth in ("fixed","fitted"):
                        triplets[meth][" / ".join(slots[wr,fam,v,meth,i,arm,w,p]["status"] for arm in arms_order())]+=1
            assert report["paired"][name.rsplit("/",1)[0]]==dict(reader_changes=moves,full_wrong_true_omission=triplets)
    assert report["reduced_calibration"]==calibrations
    def cal(wr,fam,w,v,m):
        return calibrations["/".join((wr,fam,w,v,m))]["passed"]
    for key, ds in report["deletion"].items():
        wr,v,m = key.split("/")
        assert len(ds)==10
        for i,d in enumerate(ds):
            a = [slots[wr,"delete",v,m,i,"deletion",w,"full"] for w in ("IT","ZL")]
            r = {w:slots[wr,"delete",v,m,i,"deletion",w,"reduced"] for w in ("IT","ZL")}
            fset = set(a[0]["accepted"]+a[1]["accepted"])
            rset = {f for w,z in r.items() for f in z["accepted"] if cal(wr,f,w,v,m)}
            all_reduced = {f for z in r.values() for f in z["accepted"]}
            missing = set(FAMILIES) if any(x["status"]=="unassessable" for x in a) else {
                f for f in FAMILIES for w,z in r.items() if z["status"]=="unassessable" and cal(wr,f,w,v,m)}
            assert d==dict(i=i,arm="deletion",book=a[0]["book"],offered=sorted(FAMILIES),full_admitted=sorted(fset),
                reduced_admitted=sorted(rset),reduced_only=sorted(rset-fset),all_reduced_admitted=sorted(all_reduced),
                all_reduced_only=sorted(all_reduced-fset),missing_for=sorted(missing))
    for key, out in report["combined"].items():
        wr,fam,v,m = key.split("/")
        counts=Counter(full=0,wrong_removed=0,support=0,false=0,refusals=0)
        cases = {}; books=set()
        assert [(s["i"],s["arm"]) for s in out["slots"]]==[(i,a) for i in range(10) for a in sorted(arms_order())]
        for s in out["slots"]:
            i,a=s["i"],s["arm"]
            def pair(panel):
                return {w:slots[wr,fam,v,m,i,a,w,panel] for w in ("IT","ZL")}
            full,red=pair("full"),pair("reduced")
            flags={w:"unassessable" if not cal(wr,fam,w,v,m) or z["status"]=="unassessable" else
                   ("contrary" if z["accepted"] else "retained") if a=="true_absent" else z["sensitivity"]
                   for w,z in red.items()}
            hit=sorted(set(full["IT"]["accepted"])|set(full["ZL"]["accepted"]))
            sts={z["status"] for z in full.values()}
            ok="unassessable" not in sts
            yes=a!="true_absent" and sts=={"correct"} and "contrary" not in flags.values()
            no=a=="true_absent" and sts=={"refusal"} and "contrary" not in flags.values()
            err=a=="true_absent" and len(hit)>0
            expected=dict(i=i,arm=a,book=full["IT"]["book"],offered=full["IT"]["offered"],supported=ok,
                          full_admitted=hit,reduced=flags,correct=yes,false=err,refusal=no)
            assert s==expected
            if a=="true_absent":
                counts.update(dict(support=int(ok),false=int(err),refusals=int(no)))
            else:
                counts["full" if a=="full" else "wrong_removed"]+=yes
            if s["book"]:
                books.add(s["book"])
                collapsed={k:x for k,x in s.items() if k!="i"}
                assert cases.setdefault((s["book"],tuple(s["offered"])),collapsed)==collapsed
        assert out["totals"]==counts and out["outcomes"]==list(cases.values()) and len(books)==out["distinct_books"]
        ds=report["deletion"]["/".join((wr,v,m))]
        veto=any(fam in set(x["full_admitted"])|set(x["reduced_only"]) for x in ds)
        missing=any(fam in x["missing_for"] for x in ds)
        assert (veto,missing)==(out["deletion_veto"],out["deletion_missing"])
        primary=v=="joint" and m=="fitted"
        passed=(counts["support"]==10 and min(counts["full"],counts["wrong_removed"])>=8 and
                counts["false"]<=1 and counts["refusals"]>=9 and not (veto or missing))
        test=primary and fam in {"grille","naibbe","timm"}
        assert (primary,passed if test else None,(passed and len(books)==10) if test else None)==(
            out["primary"],out["slot_mark"],out["ten_book_mark"])
    assert len(report["combined"])==48 and len(report["deletion"])==8 and len(calibrations)==96
    assert len(models)==112
    return dict(offers=len(slots),raw_cells=len(report["raw"]),combined_cells=len(report["combined"]),
                roster_models=len(models),models_with_assessable_calls=len(assessed_models),verified=True)


def arms_order():
    return ("full","wrong_absent","true_absent")
