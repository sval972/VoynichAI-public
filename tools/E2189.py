"""Bound conditional spelling order gains over two complete line readings."""
from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E2110 as prior, E2170 as alignment

base,page,encode,markers = prior.base,prior.page,prior.encode,prior.markers
SOURCE,VIEWS,HARD_SECONDS = prior.SOURCE,prior.VIEWS,prior.HARD_SECONDS
OUT = "results/E2189"
REG = "data/metadata/E2189_registration.json"
PROTOCOL = "experiments/E2189_INVENTORY_ORDER_LINE_FLOOR_PROTOCOL.md"
CODE = "tools/E2189.py"
PANELS = ("UNFAMILIAR_ORDER","FULL_ORDER","UNFAMILIAR_BAG","UNFAMILIAR_ALL")
MINIMUMS = ((150,15),(300,20),(150,15),(150,15))
MARGIN = Fraction(2,100)
GUARD = 1e-9


def frontier(lines,audit,budget):
    """Return attainable counts with lower and upper sum witnesses."""
    states={0:(0.,0.)}
    stream=lines[::-1] if audit else lines
    peak=1
    for row in stream:
        branches=row["options"]
        nxt={}
        for n,(lo,hi) in states.items():
            for count,score in branches:
                total=n+count
                low,high=lo+score,hi+score
                if total not in nxt:
                    nxt[total]=(low,high)
                else:
                    x,y=nxt[total]
                    nxt[total]=min(x,low),max(y,high)
        assert len(nxt)<=30000
        states=nxt
        peak=max(peak,len(states))
        budget()
    keys=sorted(states)
    result=dict(minimum_count=keys[0],maximum_count=keys[-1],attainable_counts=len(keys),peak_states=peak)
    if keys[0]==0:
        result.update(lower=None,upper=None,minimum_sum=None,maximum_sum=None)
        return result
    low,nlow=min((v[0]/n,n) for n,v in states.items())
    high,nhigh=max((v[1]/n,n) for n,v in states.items())
    proof_min=fsum(min(s-low*n for n,s in line["options"]) for line in lines)
    proof_max=fsum(max(s-high*n for n,s in line["options"]) for line in lines)
    assert abs(proof_min)<1e-7 and abs(proof_max)<1e-7
    result.update(lower=low,upper=high,lower_count=nlow,upper_count=nhigh,
                  minimum_sum=states[nlow][0],maximum_sum=states[nhigh][1],
                  minimum_certificate=proof_min,maximum_certificate=proof_max)
    return result


def line_scores(rows,models,stock,budget):
    result=prior.group_record(rows,models,stock,budget)
    outcomes=[]
    for panel,component in (("UNFAMILIAR","ORDER"),("FULL","ORDER"),
                             ("UNFAMILIAR","BAG"),("UNFAMILIAR","ALL")):
        c=result["panels"][panel]
        a,b=c["sums"][component]
        outcomes.append((c["n"],b-a))
    return outcomes,result["counts"]


def group_record(rows,changes,models,stock,audit,budget):
    by_line=alignment.by_line(rows,audit)
    lines=[]
    for (p,locus),original in sorted(by_line.items()):
        new=[r | dict(word=changes[p,locus,r["i"]]) for r in original]
        a,ca=line_scores(original,models,stock,budget)
        if [r["word"] for r in original]==[r["word"] for r in new]:
            b,cb=a,ca
        else:
            b,cb=line_scores(new,models,stock,budget)
        changed=any(r["word"]!=s["word"] for r,s in zip(original,new,strict=True))
        ident=sha256(encode([p,locus,[(r["i"],r["role"]) for r in original]])).hexdigest()
        lines.append(dict(identity_sha256=ident,changed=changed,options=[a,b],
                          dispositions=[ca,cb]))
    panels={}
    for i,p in enumerate(PANELS):
        records=[dict(options=[x["options"][0][i],x["options"][1][i]]) for x in lines]
        b=frontier(records,audit,budget)
        corners=[]
        for direction in range(2):
            n=sum(x["options"][direction][i][0] for x in lines)
            score=fsum(x["options"][direction][i][1] for x in lines)
            corners.append([n,score,score/n if n else None])
        b.update(corners=corners,changed_lines=sum(x["changed"] and
            any(z[i][0] for z in x["options"]) for x in lines))
        panels[p]=b
    return dict(lines=lines,panels=panels,words=len(rows))


def assess(book,panel,seed,audit):
    cells={g:z["panels"][panel] for g,z in book.items() if z["panels"][panel]["maximum_count"]>0}
    lower={g:z["lower"] for g,z in cells.items() if z["minimum_count"]>0}
    support=dict(minimum_words=sum(z["minimum_count"] for z in cells.values()),
                 maximum_words=sum(z["maximum_count"] for z in cells.values()),
                 active_groups=len(cells),positive_minimum_groups=len(lower),
                 changed_lines=sum(z["changed_lines"] for z in cells.values()),
                 changed_groups=sum(z["changed_lines"]>0 for z in cells.values()))
    n,ng=MINIMUMS[PANELS.index(panel)]
    supported=(support["minimum_words"]>=n and len(lower)==len(cells)>=ng and
               support["changed_lines"]>=12 and support["changed_groups"]>=8)
    if not supported:
        return dict(support=support,test=dict(status="UNASSESSABLE"))
    upper={g:z["upper"] for g,z in cells.items()}
    infer=prior.memory.infer
    low,high=infer(lower,seed,audit,MARGIN),infer(upper,seed,audit,MARGIN)
    status="OPEN"
    if low["status"]=="POSITIVE":
        status="POSITIVE"
    elif high["status"]=="NEGATIVE":
        status="NEGATIVE"
    elif low["status"]==high["status"]=="EQUIVALENT":
        status="EQUIVALENT"
    original={g:z["corners"][0][2] for g,z in cells.items()}
    alternate={g:z["corners"][1][2] for g,z in cells.items()}
    return dict(support=support,test=dict(status=status,lower=low,upper=high),
                corners=dict(original=infer(original,seed+1,audit,MARGIN),
                             alternate=infer(alternate,seed+2,audit,MARGIN)))


def verdict(views):
    states=[v["panels"]["UNFAMILIAR_ORDER"]["test"]["status"] for v in views.values()]
    if "UNASSESSABLE" in states:
        return "UNASSESSABLE_UNFAMILIAR_ORDER_FLOOR"
    if states==["POSITIVE","POSITIVE"]:
        return "UNFAMILIAR_ORDER_GAIN_SURVIVES_INTACT_LINES"
    if states==["NEGATIVE","NEGATIVE"]:
        return "NEGATIVE_UNFAMILIAR_ORDER_OVER_INTACT_LINES"
    if states==["EQUIVALENT","EQUIVALENT"]:
        return "UNFAMILIAR_ORDER_EQUIVALENT_OVER_INTACT_LINES"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=prior.grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        other=recorded[VIEWS[1-vi]]
        changes,coverage,identity=alignment.alternatives(rows,other,audit,budget)
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for fold in range(5):
            train=[r for r in rows if r["fold"]!=fold]
            fitting={r["group"] for r in train}
            held={g for g in groups if folds[g]==fold}
            assert fitting and held and not fitting&held and fitting|held==set(groups)
            models,stock,proof=prior.fit(train,audit,budget)
            fits[str(fold)]=dict(train=sorted(fitting),held=sorted(held),words=len(train),proof=proof,
                stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in sorted(held):
                book[g]=group_record(groups[g],changes,models,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g))
        assert set(book)==set(groups)
        panels={p:assess(book,p,2189000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        views[v]=dict(words=len(rows),alignment=coverage,identity_sha256=identity,
                      ledger=book,fits=fits,panels=panels)
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)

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

def qualify():
    from random import Random
    prior.qualify()
    rng=Random(2189)
    checked=0
    for length in range(1,10):
        for trial in range(12):
            lines=[]
            for i in range(length):
                choices=[(rng.randint(0,4),rng.uniform(-3,5)) for _ in range(2)]
                lines.append(dict(options=choices))
            scores=[(sum(v[0] for v in option),fsum(v[1] for v in option))
                    for option in product(*(z["options"] for z in lines))]
            for audit in (False,True):
                p=frontier(lines,audit,lambda:None)
                assert p["minimum_count"]==min(n for n,_ in scores)
                assert p["maximum_count"]==max(n for n,_ in scores)
                if p["minimum_count"]:
                    rates=[score/n for n,score in scores]
                    assert abs(p["lower"]-min(rates))<1e-10
                    assert abs(p["upper"]-max(rates))<1e-10
                else:
                    assert p["lower"] is None and p["upper"] is None
                checked+=1
    return checked


def fixture():
    from tools import E2187 as matched
    literal=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in matched.fixture():
        tokens,units,spans=(row[k].copy() for k in ("tokens","units","spans"))
        if row["source"]=="IT" and row["source_line_start"]%3==0:
            tokens=[w if j==0 else w[:2]+w[3:6]+w[2]+w[-2:] for j,w in enumerate(tokens)]
        for j in range(1,len(tokens)):
            w=tokens[j]
            units[j]=[literal[c] for c in w]
            spans[j]=[dict(start=i,end=i+1,code=u,rule_line=1) for i,u in enumerate(units[j])]
        yield row|dict(tokens=tokens,units=units,spans=spans),split,folds


def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        checks=qualify()
        p=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as f:
            for row,split,folds in fixture():
                f.write(encode(row))
        h=base.sha(p)
        run_once(p,h,split,folds,out,False,"0"*40,True)
        alignment.verify_producer_receipt(out,"0"*40,p)
        receipt=run_once(p,h,split,folds,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        z=base.readgz(out+"/producer.json.gz")
        assert all(v["panels"]["UNFAMILIAR_ORDER"]["support"]["minimum_words"]>=150
                   and v["panels"]["UNFAMILIAR_ORDER"]["test"]["status"]!="UNASSESSABLE"
                   for v in z["views"].values())
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,exact_frontier_cases=checks,
        checks=["variable counts and signed scores versus exhaustive coherent binary line assignments",
                "both full invented original role models with genuinely changed full line readings",
                "source and fit custody, exact score telescopes and integer support"]))
    print(out+"/qualification.json")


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
        alignment.verify_producer_receipt(OUT,freeze,path)
    print(json.dumps(run_once(path,digest,split,folds,OUT,audit,freeze)))


if __name__=="__main__":
    main()
