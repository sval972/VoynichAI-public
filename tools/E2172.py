"""Bound distinct one-symbol returns across intact held TRAIN line readings."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2164 as redraw, E2170 as floor

SOURCE,VIEWS,HARD_SECONDS = floor.SOURCE,floor.VIEWS,floor.HARD_SECONDS
base,page,encode,markers = floor.base,floor.page,floor.encode,floor.markers
OUT = "results/E2172"
REG = "data/metadata/E2172_registration.json"
PROTOCOL = "experiments/E2172_INTERRUPTED_VARIANT_LINE_FLOOR_PROTOCOL.md"
CODE = "tools/E2172.py"
EVENTS = ("EXACT","DISTINCT")
COLUMNS = floor.COLUMNS*len(EVENTS)


def return_measures(anchor, middle, target, role, masked, audit):
    shape=redraw.shape
    if shape(anchor)!=shape(target) or shape(anchor)==shape(middle):
        return (0.,0,0,0.,0,0)
    exact,distinct,*_ = masked(anchor,role)
    assert 0.<exact<=1. and 0.<=distinct<=1. and exact+distinct<=1.+1e-10
    copied = int(anchor==target)
    changed = int(redraw.change_site(anchor,target,audit) is not None)
    assert copied+changed<=1
    return copied-exact,1,copied,changed-distinct,1,changed


def page_record(rows, alternatives, masked, audit, budget):
    line_ids = sorted({(r["source_line_start"],r["locus"]) for r in rows})
    index = {k:i for i,k in enumerate(line_ids)}
    pending = []
    changed = {index[r["source_line_start"],r["locus"]] for r in rows if (
        r["word"]!=alternatives[r["page"],r["locus"],r["i"]])}
    geometry = Counter()
    for triple in floor.combinations_at_page(rows,audit):
        role = triple[-1]["role"]
        assert all(r["role"]==role for r in triple)
        ids = [index[r["source_line_start"],r["locus"]] for r in triple]
        inside = len(set(ids))==1
        active = tuple(sorted(set(ids).intersection(changed)))
        options = [(r["word"],alternatives[r["page"],r["locus"],r["i"]]) for r in triple]
        scores = []
        for choice in product((0,1),repeat=len(active)):
            assignment = dict(zip(active,choice,strict=True))
            words = [pair[assignment.get(k,0)] for pair,k in zip(options,ids,strict=True)]
            m = return_measures(*words,role,masked,audit)
            scores.append((*m,*(m if inside else (0.,0,0,0.,0,0))))
        identity = [tuple((r["locus"],r["i"]) for r in triple),role,ids]
        pending.append((identity,floor.Factor(active,tuple(scores)),inside))
        geometry["ALL"]+=1
        geometry["WITHIN_LINE"]+=int(inside)
        if geometry["ALL"]%128==0:
            budget()
    pending.sort(key=lambda x:x[0])
    factors = [f for _,f,_ in pending]
    width = (floor.frontier_width(factors),floor.frontier_width(factors,True))
    assert max(width)<=12
    (low,high),_ = floor.bounds(factors,COLUMNS,reverse=audit)
    levels = dict(floor=low,ceiling=high,original=floor.corner(factors,COLUMNS,0),
                  alternate_corner=floor.corner(factors,COLUMNS,1))
    assert all(lo-1e-10<=x<=hi+1e-10 for k in ("original","alternate_corner")
               for lo,hi,x in zip(low,high,levels[k],strict=True))
    active_lines = {p:len({i for _,f,inside in pending if p=="ALL" or inside
                           for i in f.lines}) for p in floor.PANELS}
    return dict(geometry=dict(geometry),variables=active_lines,levels=levels,frontier=width,
                identity_sha256=sha256(encode([k for k,_,_ in pending])).hexdigest(),
                factors=[[list(f.lines),f.scores,inside] for _,f,inside in pending])


def event_book(ledger, event):
    offset = 3*EVENTS.index(event)
    extract = lambda v: (*v[offset:offset+3],*v[offset+6:offset+9])
    return {g:{p:{k:z[k] for k in ("geometry","variables")} | dict(
        levels={k:extract(val) for k,val in z["levels"].items()}) for p,z in pages.items()}
        for g,pages in ledger.items()}


def summarize(ledger, number, audit):
    return {e:{p:floor.assess(book,p,2172000+1000*number+100*j+10*i,audit)
               for j,p in enumerate(floor.PANELS)}
            for i,e in enumerate(EVENTS) for book in (event_book(ledger,e),)}


def verdict(views):
    exact = [v["events"]["EXACT"]["ALL"] for v in views.values()]
    distinct = [v["events"]["DISTINCT"]["ALL"] for v in views.values()]
    if any(not p["support"]["passes"] for p in distinct):
        return "UNASSESSABLE_PRIMARY"
    if all(p["levels"]["FLOOR"]["test"]["status"]=="POSITIVE" for p in distinct):
        return "DISTINCT_EXCESS_SURVIVES_LINE_CHOICES"
    if all(p["levels"]["ORIGINAL"]["test"]["status"]=="POSITIVE" for p in distinct):
        return "DISTINCT_ORIGINAL_POSITIVE_FLOOR_OPEN_OR_NEGATIVE"
    if all(p["levels"]["FLOOR"]["test"]["status"]=="POSITIVE" for p in exact):
        return "EXACT_EXCESS_DISTINCT_UNRESOLVED"
    return "OPEN_OR_MIXED"


def direct_variant(q, anchor, role):
    shape=redraw.shape(anchor)
    mass, denom = q(anchor,role)
    other = [anchor[:i]+c+anchor[i+1:] for i,old in enumerate(anchor)
             for c in floor.grouped.ALPHABET if c!=old]
    same = [w for w in other if redraw.shape(w)==shape]
    assert len(same)==len(set(same))
    return mass/denom,fsum(q(w,role)[0] for w in same)/denom


def check_fit(q,masked,rows,budget):
    # Check fitted forms and shape edges, including unfamiliar anchors.
    roles = sorted({r["role"] for r in rows})
    examples = []
    for r in roles:
        pool = sorted({v["word"] for v in rows if v["role"]==r},key=lambda w:(len(w),w))
        probes = [pool[0],pool[len(pool)//2],pool[-1],"q","y","qazay","zazaz"]
        for w in sorted(set(probes)):
            direct = direct_variant(q,w,r)
            measured = masked(w,r)[:2]
            error = max(abs(x-y) for x,y in zip(direct,measured,strict=True))
            assert error <= 2e-10
            examples.append((len(w),r,error))
            budget()
    return dict(anchors=len(examples),max_delta=max(x[2] for x in examples))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,source = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    original = floor.grouped.input_rows(raw,entries,audit,budget)
    views = {}
    for i,v in enumerate(VIEWS):
        rows = original[v]
        assert len(rows)==(5000,12676)[i]
        alt,counts,identity = floor.alternatives(rows,original[VIEWS[1-i]],audit,budget)
        groups = defaultdict(lambda:defaultdict(list))
        for row in rows:
            groups[row["group"]][row["page"]].append(row)
        ledger,fits = {},{}
        for f in range(5):
            reserve = (f+1)%5
            trained = {g for g in groups if folds[g] not in (f,reserve)}
            reserved = {g for g in groups if folds[g]==reserve}
            held = {g for g in groups if folds[g]==f}
            assert trained and reserved and held
            train = [r for r in rows if r["group"] in trained]
            q,masked,stock,proof = redraw.fitted(train,audit,budget)
            probes = check_fit(q,masked,train,budget)
            fits[str(f)] = dict(train=sorted(trained),reserved=sorted(reserved),held=sorted(held),
                                train_slots=len(train),shape_proof=proof,masked_probes=probes)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=f,probes=probes["anchors"]))
            for g in sorted(held):
                ledger[g] = {p:page_record(rs,alt,masked,audit,budget) for p,rs in sorted(groups[g].items())}
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,pages=len(groups[g])))
        assert set(ledger)==set(groups)
        tests = summarize(ledger,i,audit)
        for p in floor.PANELS:
            assert tests["EXACT"][p]["support"]==tests["DISTINCT"][p]["support"]
            for level in floor.LEVELS:
                assert tests["EXACT"][p]["levels"][level]["return_opportunities"]==(
                    tests["DISTINCT"][p]["levels"][level]["return_opportunities"])
        if not owned:
            assert tests["EXACT"]["ALL"]["support"]["slots"]==(4514,12121)[i]
            e=tests["EXACT"]["ALL"]["levels"]["ORIGINAL"]
            assert (e["return_opportunities"],e["repeat_events"])==((315,44),(936,129))[i]
        views[v] = dict(words=len(rows),alignment=dict(counts=counts,identity_sha256=identity),
                        fits=fits,ledger=ledger,events=tests)
    return dict(outcome=verdict(views),views=views,source_policy_counts=source,protected_access=False)


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = "auditor" if audit else "producer"
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f"{out}/{phase}_started.json",dict(freeze=freeze,owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        if peak >= 768*1024**2 or time.monotonic()-start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT/out/f"{phase}_progress.jsonl").open("xb") as stream:
            def checkpoint(row):
                stream.write(encode(row))
                stream.flush()
                assert stream.tell()<1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json",dict(
                path=path,sha256=digest,role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path,digest,True)
            result = evaluate(raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<8*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json",dict(
            freeze=freeze,error_type=type(error).__name__,error=str(error),consumed=consumed,
            remaining_passes_retired=True,elapsed=time.monotonic()-start,peak_working_set_bytes=peak))
        raise


def fixture():
    from tools import E2159

    for row,split,folds in floor.owned_records():
        tokens,units,spans = (row[k].copy() for k in ("tokens","units","spans"))
        counts = Counter()
        for i in range(1,len(tokens)):
            role = E2159.whole.prior.prefix.role(i,len(tokens))
            counts[role]+=1
            if counts[role]!=3 or len(tokens[i])!=len(tokens[i-2]):
                continue
            anchor = tokens[i-2]
            line = int(row["locus_id"].rsplit(".",1)[-1])
            alternates = "lhm" if row["source"]=="IT" and line%3==0 else "hml"
            changed = next(c for c in alternates if c!=anchor[-2])
            w = anchor[:-2]+changed+anchor[-1]
            raw = units[i-2].copy()
            raw[-2] = "A"+("123456789abcdefghijklmnopq"["abcdefghijklmnopqrstuvwxyz".index(w[-2])])
            tokens[i],units[i] = w,raw
            spans[i] = [dict(start=j,end=j+1,code=k,rule_line=1) for j,k in enumerate(raw)]
        yield row | dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    folder = OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        floor.qualify()
        redraw.qualify()
        p = folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row,split,folds in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,split,folds,folder,False,"0"*40,True)
        floor.verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,split,folds,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        z=base.readgz(folder+"/producer.json.gz")
        assert receipt["outcome"]=="DISTINCT_EXCESS_SURVIVES_LINE_CHOICES"
        assert all(v["events"]["DISTINCT"]["ALL"]["support"]["passes"] and
                   v["alignment"]["counts"]["aligned_changed"]>20 for v in z["views"].values())
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=["distinct and exact alternative outcomes",
        "full fitted masked probabilities verified against finite enumeration",
        "both native-style paths preserve original same-role tapes and intact reading choices"]))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:]==["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze=sys.argv[sys.argv.index("--freeze-commit")+1]
    reg=base.load(REG)
    assert reg["source"]==SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p)==h for p,h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"]=="PASS"
    assert len(freeze)==40 and subprocess.check_output(
        ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(["git","show",f"{freeze}:{p}"],cwd=ROOT)).hexdigest()==base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS",json.dumps(dict(phase_started=False)))
        return
    split,folds=markers.aligned.edit.coverage.setup.layout_metadata()
    audit="--audit" in sys.argv
    phase="auditor" if audit else "producer"
    assert not (ROOT/OUT/f"{phase}_started.json").exists()
    path,digest=next(iter(SOURCE.items()))
    if audit:
        floor.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
