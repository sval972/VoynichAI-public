"""Calibrate the supplied midpoint test on a documented abbreviation pair."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1936 as bridge
from tools import E1774 as history

half = bridge.half
base, page, encode = bridge.base, bridge.page, bridge.encode
partition = bridge.partition
SOURCE = history.historical.SOURCE
OUT = "results/E1940"
REG = "data/metadata/E1940_registration.json"
PROTOCOL = "experiments/E1940_HISTORICAL_MIDPOINT_INTERVENTION_PROTOCOL.md"
CODE = "tools/E1940.py"
FORMS, ORIENTATIONS, MODELS = history.FORMS, bridge.ORIENTATIONS, bridge.MODELS
CAP = history.PAGE_CAP


def select(rows,audit):
    groups=defaultdict(list)
    for r in rows:
        assert r["page"]==r["group"]
        groups[r["page"]].append(r)
    chosen={}
    out={}
    for name,rs in sorted(groups.items()):
        def priority(r):
            return sha256(encode(["E1774",name,r["id"]])).digest(),str(r["id"])
        if audit:
            indices=sorted(range(len(rs)),key=lambda i:priority(rs[i]))
            selected=[rs[i] for i in indices[:CAP]]
        else:
            selected=sorted(rs,key=priority)[:CAP]
        assert len({r["id"] for r in selected})==len(selected) and len(selected)<=CAP
        n=len({r["locus"] for r in selected})
        active=sum(r["words"][0]!=r["words"][1] for r in selected)
        out[name]=dict(available=len(rs),selected=len(selected),line_events=n,
                       changed=active,assessed=n>=3,ids_sha=sha256(encode([r["id"] for r in selected])).hexdigest())
        if n>=3:
            chosen[name]=selected
    return chosen,out


def pair_slots(r):
    q=[]
    for i,z in enumerate(r):
        aligned=[]
        for w in z["words"]:
            h,t=half.half.split(w)
            assert 5<=len(w)<=12 and h and t
            aligned.append(half.Slot(z["locus"],i,h,t,(len(w),1,h[-1]+t[0])))
        q.append(aligned)
    return tuple([a[j] for a in q] for j in range(2))


def effect(rows,seed,audit,m):
    d={g:float(y) for g,y in rows.items()}
    x=partition.effects.effect(d,seed,audit)[0]
    b=(x["mean"],*x["deletion"],*x["range"])
    return x | dict(
        equivalent=max(map(abs,b))<m,
        positive=min(x["mean"],x["deletion"][0])>m and x["range"][0]>0,
        negative=max(x["mean"],x["deletion"][1])<-m and x["range"][1]<0)


def evaluate(raw,audit,budget,checkpoint,owned):
    rows,lineage=history.paired_history(raw,audit,budget,owned)
    groups,selections=select(rows,audit)
    frames={p:dict(zip(FORMS,pair_slots(rs),strict=True)) for p,rs in groups.items()}
    support={}
    for form in FORMS:
        support[form]={}
        for orientation in ORIENTATIONS:
            q={p:bridge.support(x[form],orientation) for p,x in frames.items()}
            n=sum(s[1] for s in q.values())
            g=sum(s[1]>0 for s in q.values())
            support[form][orientation]=dict(tokens=n,pages=g,passes=n>=200 and g>=25)
    changed=sum(z["changed"] for z in selections.values() if z["assessed"])
    checkpoint(dict(stage="PAIRED_HISTORICAL_PANEL",source_paired=len(rows),pages=len(groups),
                    expansions=changed,support=support))
    out=dict(selections=selections,lineage=lineage,support=support,eligible_expansions=changed,
             source_used="DERIVED_E013_PAIRED_ONLY")
    prefix="HISTORICAL_MIDPOINT_INTERVENTION_"
    if not changed or not all(x["passes"] for s in support.values() for x in s.values()):
        return out | dict(outcome=prefix+"UNASSESSABLE")
    ledger={}
    for p,d in sorted(frames.items()):
        budget()
        z={f:bridge.evaluate_page(rs,audit) for f,rs in d.items()}
        assert len({r["opportunity"][0] for r in z.values()})==1
        ledger[p]=z
        checkpoint(dict(stage="HISTORICAL_PAGE_RECURRENCE",page=p,slots=len(groups[p])))
    comparisons,all_same,flips={},[],[]
    for j,ori in enumerate(ORIENTATIONS):
        base_seed=1940000+100*j
        panels={}
        for i,(name,margin) in enumerate((("EXACT",1),("NEAR",5))):
            scientific,native={},{}
            for a,form in enumerate(FORMS):
                n={p:z[form]["opportunity"][i] for p,z in ledger.items() if z[form]["opportunity"][i]}
                observed={p:Fraction(1000*ledger[p][form]["observed"][i],v) for p,v in n.items()}
                fitted={}
                residuals={}
                for b,model in enumerate(MODELS):
                    expected={p:1000*Fraction(*ledger[p][form]["predictions"][ori][model][i])/v
                              for p,v in n.items()}
                    residuals[model]={p:observed[p]-expected[p] for p in n}
                    fitted[model]=effect(residuals[model],base_seed+20*i+4*a+b,audit,margin) | dict(
                        observed=float(sum(observed.values())/len(n)),expected=float(sum(expected.values())/len(n)),
                        pages=len(n))
                gain={p:abs(residuals["STOCK"][p])-abs(residuals["BRIDGE_COUNTS"][p]) for p in n}
                native[form]=gain
                gain_summary=effect(gain,base_seed+20*i+4*a+2,audit,margin)
                scientific[form]=dict(rates=fitted,absolute_error_gain=gain_summary)
                if i==0:
                    all_same.append(gain_summary["positive"])
            a,b=(native[z] for z in FORMS)
            contrast={p:a[p]-b[p] for p in sorted(a.keys() & b.keys())}
            assert i!=0 or contrast.keys()==ledger.keys()
            spread=effect(contrast,base_seed+20*i+15,audit,.5 if i==0 else margin)
            panels[name]=dict(forms=scientific,abbreviated_minus_expanded=spread,paired_pages=len(contrast))
            if i==0:
                flips.append((spread["positive"],spread["negative"]))
        comparisons[ori]=panels
    if all(a for a,_ in flips):
        decision="ABBREVIATED_GAIN_LARGER"
    elif all(b for _,b in flips):
        decision="EXPANDED_GAIN_LARGER"
    elif all(all_same):
        decision="SHARED_EXACT_GAIN"
    else:
        decision="OPEN"
    return out | dict(outcome=prefix+decision,ledger=ledger,comparisons=comparisons)


def rec(index,p,l,w,v=None,excluded=False):
    lineage=dict(record_id="owned"+str(index),byte_start=3*index,page_event_path=p,
                line_event_path=p+".row"+str(l))
    if excluded:
        return lineage | dict(status="excluded",reason="synthetic exclusion")
    if v is None:
        return lineage | dict(status="accepted",**{"class":"unchanged"},outside_chunks=[w],
                              spans=[],facs=w,dipl=w)
    return lineage | dict(status="accepted",**{"class":"marked_changed"},outside_chunks=[w[:-1],""],
                          spans=[dict(facs=dict(text=w[-1]),dipl=dict(text=v))],facs=w,dipl=w[:-1]+v)


def qualify():
    first=rec(1,"hist.1",1,"aabbaa")
    second=rec(2,"hist.1",1,"aabbaa","e")
    excluded=rec(3,"hist.1",2,"",excluded=True)
    keep=rec(4,"hist.1",2,"abaaaa","b")
    raw=b"".join(map(encode,(first,second,excluded,keep)))
    a,b=[history.paired_history(raw,test,lambda:None,True) for test in (False,True)]
    assert a==b and [x["id"] for x in a[0]]==["owned2","owned4"]
    assert a[0][0]["words"]==["aabbaa","aabbae"]
    data=[]
    for i in range(100):
        data.append(dict(group="hist.1",page="hist.1",locus="hist.1.row"+str(i%9),id=str(i),
                         words=["aaaaaa","aabaaa"]))
    choices, info=select(data,False)
    assert (choices,info)==select(data,True)
    assert info["hist.1"]["selected"]==CAP and info["hist.1"]["changed"]==CAP


def fixture():
    # Independent written positions: crossed midpoint signs, repeated words,
    # and explicitly paired suffix expansions. No borrowed historical spelling.
    rc=0
    for j in range(123):
        p="owned.page."+str(j)
        for l in range(12):
            for i in range(35):
                typ=(i+3*l+j)%12
                a=("a","b","b")[typ%3]
                u=("a","b")[(typ//2)%2]
                v=("a","b")[(typ//3+l)%2]
                w=a+"ba"+u+v+"ba"+("b" if i%5 else "e")
                end=("a" if typ%2 else "e") if i%3!=0 else None
                if end==w[-1]:
                    end=None
                yield rec(rc,p,l,w,end,excluded=i%17==0)
                rc+=1


def run_once(path,digest,out,audit,freeze,owned=False):
    phase="auditor" if audit else "producer"
    start,peak,consumed=time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak=max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                budget()
            base.write(f"{out}/{phase}_source_journal.json",dict(path=path,sha256=digest,
                       role="DERIVED_E013_PAIRED_HISTORICAL"))
            consumed.append(path)
            raw=history.historical.historical.read(path,digest)
            result=evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",
            dict(freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
                 remaining_passes_retired=True,elapsed=time.monotonic()-start))
        raise


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        p=out+"/invented_historical.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        for audit in (False,True):
            receipt=run_once(p,base.sha(p),out,audit,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        result=base.readgz(out+"/producer.json.gz")
        assert result["eligible_expansions"]>0 and len(result["ledger"])==123
        assert all(z["passes"] for q in result["support"].values() for z in q.values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,complete=receipt,
        checks=["independent marker alignment","unchanged page-event cap and exclusions",
                "separate midpoint arithmetic and paired outcomes","two full invented phases"]))
    print(out+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys()&reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS")
        return
    print(json.dumps(run_once(*next(iter(SOURCE.items())),OUT,"--audit" in sys.argv,freeze)))


if __name__=="__main__":
    main()
