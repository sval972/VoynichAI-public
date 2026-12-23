"""Compare historical interrupted variants at a fixed width path and archival spelling update."""
from collections import Counter,defaultdict,deque
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2083 as known, E2173 as inventory

SOURCE,HARD_SECONDS=known.SOURCE,known.HARD_SECONDS
base,page,encode=known.base,known.page,known.encode
historical,previous=known.historical,known.previous
OUT="results/E2176"
REG="data/metadata/E2176_registration.json"
PROTOCOL="experiments/E2176_HISTORICAL_INTERRUPTED_VARIANTS_PROTOCOL.md"
CODE="tools/E2176.py"
ROLE=known.sequence.prior.whole.prior.prefix.role
PANELS=("ALL","WITHIN_LINE","CROSS_LINE")
VIEWS=("WRITTEN","WIDTH_NEUTRAL")
EVENTS=("EXACT","DISTINCT")
MARGIN=Fraction(2,1000)
LIMITS={"ALL":(1000,400,40,100,30,100,30),
        "WITHIN_LINE":(600,200,25,60,18,60,18),"CROSS_LINE":(600,200,25,60,18,60,18)}


def triplets(rows,audit):
    if audit:
        tapes=defaultdict(list)
        for row in rows:
            tapes[row[2]].append(row)
        for tape in tapes.values():
            yield from zip(tape,tape[1:],tape[2:])
    else:
        memory=defaultdict(lambda:deque(maxlen=3))
        for row in rows:
            tape=memory[row[2]]
            tape.append(row)
            if len(tape)==3:
                yield tuple(tape)


def page_record(lines,audit,budget):
    rows=[]
    counts=Counter()
    for rank,loc in enumerate(sorted(lines,key=lambda k:lines[k][0][0])):
        source=lines[loc]
        counts["records"]+=len(source)
        if any(a[2] is None for a in source):
            counts["has_excluded"]+=1
            continue
        if len(source)<4:
            counts["short"]+=1
            continue
        counts.update(admitted_lines=1,first_words=1,admitted_words=len(source))
        for i,(start,rid,(a,b)) in enumerate(source[1:],1):
            assert len(a)==len(b)
            rows.append((start,rid,ROLE(i,len(source)),rank,a,b))
            counts["treated_words"]+=a!=b
    rows.sort()
    _,roles=known.record_repeats(rows,audit)
    pools=(defaultdict(list),defaultdict(list))
    for r in rows:
        k=r[2],len(r[4])
        for col,pool in enumerate(pools,4):
            pool[k].append(r[col])
    refs={}
    geometry=Counter()
    returns=[]
    for a,b,c in triplets(rows,audit):
        assert a[0]<b[0]<c[0] and a[2]==b[2]==c[2]
        same_line=a[3]==b[3]==c[3]
        geometry["ALL"]+=1
        geometry["WITHIN_LINE" if same_line else "CROSS_LINE"]+=1
        width=len(a[4])
        if width!=len(c[4]) or width==len(b[4]):
            continue
        key=a[2],width
        if key not in refs:
            refs[key]=[inventory.pair_counts(pool[key],pool[key],True,audit) for pool in pools]
            budget()
        values=[]
        for col,(n,numx,numd) in zip((4,5),refs[key],strict=True):
            distance=sum(x!=y for x,y in zip(a[col],c[col],strict=True))
            eq,variant=int(distance==0),int(distance==1)
            assert (numx>0 if eq else numx<n) and (numd>0 if variant else numd<n)
            values.append([eq,variant,n,numx,numd])
        treated=(a[4]!=a[5] or c[4]!=c[5])
        returns.append((a[0],c[0],[same_line,treated,*values]))
    proof=sha256(encode([(r[0],r[1],r[2],r[3],len(r[4])) for r in rows])).hexdigest()
    assert counts["admitted_words"]-counts["first_words"]==len(rows)
    return dict(lines=len(lines),counts=dict(counts),role_slots=roles,geometry=dict(geometry),
                observations=[row for _,_,row in sorted(returns)],proof=proof)


def select(row,panel):
    return panel=="ALL" or row[0]==(panel=="WITHIN_LINE")


def summarize(book,panel,seed,audit):
    samples={}
    for p,x in sorted(book.items()):
        n=x["geometry"].get(panel,0)
        if n:
            samples[p]=(n,[r for r in x["observations"] if select(r,panel)])
    windows=sum(n for n,_ in samples.values())
    r=sum(len(row) for _,row in samples.values())
    page_events=sum(bool(row) for _,row in samples.values())
    treated=sum(x[1] for _,row in samples.values() for x in row)
    treated_pages=sum(any(x[1] for x in row) for _,row in samples.values())
    limit=LIMITS[panel]
    ok=all(x>=y for x,y in zip((windows,r,page_events),limit[:3],strict=True))
    results={}
    for i,event in enumerate(EVENTS):
        rates={}
        tests={}
        for j,v in enumerate(VIEWS):
            predicted_counts=[]
            event_counts=[]
            informative_groups=variable=0
            per_page={}
            for p,(n,rows) in samples.items():
                cells=[x[2+j] for x in rows]
                observed=sum(x[i] for x in cells)
                expected=sum((Fraction(x[3+i],x[2]) for x in cells),Fraction())
                count=sum(0<x[3+i]<x[2] for x in cells)
                variable+=count
                informative_groups+=count>0
                predicted_counts.append(expected)
                event_counts.append(observed)
                per_page[p]=(observed-expected)/n
            rates[v]=per_page
            support=ok and variable>=limit[3] and informative_groups>=limit[4]
            estimate=inventory.floor.memory.infer({p:float(s) for p,s in per_page.items()},seed+10*i+j,audit,MARGIN) if support else dict(status="UNASSESSABLE")
            total=sum(predicted_counts,Fraction())
            tests[v]=dict(informative=variable,informative_pages=informative_groups,
                          observed=sum(event_counts),expected=(total.numerator,total.denominator),test=estimate)
        update={p:float(rates["WIDTH_NEUTRAL"][p]-rate) for p,rate in rates["WRITTEN"].items()}
        enough=ok and treated>=limit[5] and treated_pages>=limit[6]
        gains=sum(x[2][i]<x[3][i] for _,rr in samples.values() for x in rr)
        losses=sum(x[2][i]>x[3][i] for _,rr in samples.values() for x in rr)
        tests["PAIRED"]=dict(gains=gains,losses=losses,treated=treated,treated_pages=treated_pages,
                             test=inventory.floor.memory.infer(update,seed+10*i+2,audit,MARGIN)
                             if enough else dict(status="UNASSESSABLE"))
        assert tests["WIDTH_NEUTRAL"]["observed"]-tests["WRITTEN"]["observed"]==gains-losses
        results[event]=tests
    return dict(windows=windows,returns=r,return_pages=page_events,group_pages=len(samples),events=results)


def verdict(panels):
    state=panels["ALL"]["events"]["DISTINCT"]["WRITTEN"]["test"]["status"]
    return "WRITTEN_VARIANT_"+state


def evaluate(raw,audit,budget,checkpoint,owned):
    lines=defaultdict(lambda:defaultdict(list))
    census=Counter()
    unassigned=Counter()
    seen=set()
    end=-1
    for i,row in enumerate(raw.splitlines()):
        if i%1024==0:
            checkpoint(dict(stage="SOURCE_ALIGNMENT",records=i))
        r=json.loads(row)
        rid,start=r["record_id"],r["byte_start"]
        assert start>end and rid not in seen
        end=start
        seen.add(rid)
        p,l=(r[k] for k in ("page_event_path","line_event_path"))
        disposition=r["status"]
        census[disposition]+=1
        if disposition=="excluded":
            assert r["reason"]
            pair=None
        else:
            assert disposition=="accepted" and p and l
            a,b=r["facs"],r["dipl"]
            status=r["class"]
            census[status]+=1
            assert isinstance(a,str) and isinstance(b,str) and a and b
            if status=="marked_changed":
                assert a!=b and historical.previous_study.calibration.spans_of(r,audit)
                census["width_preserving"]+=int(len(a)==len(b))
                census["width_changing"]+=int(len(a)!=len(b))
            else:
                assert status in ("unchanged","marked_unchanged") and a==b
            pair=(a,b) if len(a)==len(b) else (a,a)
        if p and l:
            lines[p][l].append((start,rid,pair))
        else:
            unassigned[disposition]+=1
    ledger={}
    for p,rows in sorted(lines.items()):
        ledger[p]=page_record(rows,audit,budget)
        checkpoint(dict(stage="PAGE_COMPLETE",page=p,lines=len(rows),admitted=ledger[p]["counts"].get("admitted_lines",0)))
    history={k:census[k] for k in known.known.hist.EXPECTED}
    assert sum(r["counts"]["records"] for r in ledger.values())+unassigned.total()==len(seen)
    if not owned:
        assert history==known.known.hist.EXPECTED
        assert sum(z["lines"] for z in ledger.values())==3929
        assert sum(z["counts"].get("admitted_lines",0) for z in ledger.values())==1689
        assert (census["width_preserving"],census["width_changing"])==(5900,15375)
    panels={k:summarize(ledger,k,2176000+100*i,audit) for i,k in enumerate(PANELS)}
    if not owned:
        assert sum(sum(r["role_slots"].values()) for r in ledger.values())==25839
        assert sum(r["counts"].get("treated_words",0) for r in ledger.values())==2575
    return dict(outcome=verdict(panels),panels=panels,ledger=ledger,source_counts=dict(census),
                unassigned=dict(unassigned),protected_access=False)


def verify_producer_receipt(out,freeze,expected):
    receipt=base.load(f"{out}/producer_complete.json")
    assert receipt["freeze_commit"]==freeze and receipt["status"]=="COMPLETE"
    assert receipt["sources_consumed"]==[expected]
    assert not (ROOT/out/"producer_original_failure.json").exists()


def run_once(path, digest, out, audit, freeze, owned=False):
    phase = "auditor" if audit else "producer"
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f"{out}/{phase}_started.json", dict(freeze=freeze, owned=owned))

    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        if peak >= 768 * 1024**2 or time.monotonic() - start >= HARD_SECONDS:
            raise RuntimeError("time or memory cap exceeded")

    try:
        with (ROOT / out / f"{phase}_progress.jsonl").open("xb") as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 1024**2
                budget()

            base.write(f"{out}/{phase}_source_journal.json", dict(
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E013_PAIRED_ONLY"))
            consumed.append(path)
            raw = previous.archive.read(path,digest)
            result = evaluate(raw,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise





def qualify():
    assert ROLE.__module__=="tools.E1711"
    assert [ROLE(i,5) for i in range(1,5)]==["SECOND","INTERIOR","INTERIOR","LAST"]
    inventory.qualify()
    known.qualify()
    rows=[]
    for i,(w,b,r) in enumerate((("abda","abda",1),("moran","moran",1),
                                  ("abea","abda",1),("frons","frons",1),("abba","abba",1)),1):
        rows.append((i,str(i),"INTERIOR",r,w,b))
    expected={tuple(x[0] for x in triple) for triple in triplets(rows,False)}
    assert expected=={(1,2,3),(2,3,4),(3,4,5)}
    assert expected=={tuple(x[0] for x in triple) for triple in triplets(rows,True)}


def fixture():
    idx=0
    for p in range(123):
        page_id=f"owned-{p:03d}"
        for line in range(50):
            lid=f"line-{line:02d}"
            prefix,suffix,a,b=("ab","a","d","e") if line%2==0 else ("jk","n","l","m")
            initial=("primus","secundus",prefix+a+suffix,"faber")
            for w in initial:
                yield previous.plain(page_id,lid,idx,w)
                idx+=1
            yield known.known.prior.example(page_id,lid,idx,[prefix,suffix],[(b,a)])
            idx+=1
            for w in ("tractus","pergamenum","frons","vasto","scriptor"):
                yield previous.plain(page_id,lid,idx,w)
                idx+=1
            yield known.known.prior.example(page_id,lid,idx,["a","z"],[("x","yw")])
            idx+=1
            if line in (3,4):
                yield previous.plain(page_id,lid,idx,"absent") | dict(status="excluded",reason="owned line exclusion")
                idx+=1


def owned():
    folder=OUT+"/owned/"+str(time.time_ns())
    base.write(folder+"/started.json",dict(source_payload_reads=0,protected_payload_reads=0))
    try:
        qualify()
        p=folder+"/invented.jsonl.gz"
        with gzip.open(ROOT/p,"xb") as stream:
            for row in fixture():
                stream.write(encode(row))
        digest=base.sha(p)
        run_once(p,digest,folder,False,"0"*40,True)
        verify_producer_receipt(folder,"0"*40,p)
        receipt=run_once(p,digest,folder,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS" and receipt["outcome"]=="WRITTEN_VARIANT_POSITIVE"
        z=base.readgz(folder+"/producer.json.gz")
        d=z["panels"]["ALL"]["events"]["DISTINCT"]
        assert d["PAIRED"]["test"]["status"]=="NEGATIVE" and d["PAIRED"]["losses"]>0
    except BaseException as error:
        base.write(folder+"/original_owned_failure.json",dict(error_type=type(error).__name__,
                   error=str(error),source_payload_reads=0,protected_payload_reads=0))
        raise
    base.write(folder+"/qualification.json",dict(status="PASS",source_payload_reads=0,
        protected_payload_reads=0,complete=receipt,checks=[
        "actual archived three-role callable, unchanged complete line projection",
        "both full constructed producer and auditor paths distinguish written excess and intervention loss",
        "independent integer occurrence counts and exact line exclusions"]))
    print(folder+"/qualification.json")


def main():
    if sys.argv[1:] == ["--owned"]:
        owned()
        return
    assert "--freeze-commit" in sys.argv
    freeze = sys.argv[sys.argv.index("--freeze-commit") + 1]
    reg = base.load(REG)
    assert reg["source"] == SOURCE and not (SOURCE.keys() & reg["bindings"].keys())
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    assert base.load(reg["qualification"])["status"] == "PASS"
    assert len(freeze) == 40 and subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == freeze
    for p in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(["git", "show", f"{freeze}:{p}"], cwd=ROOT)).hexdigest() == base.sha(p)
    if "--preflight" in sys.argv:
        print("PREFLIGHT_PASS", json.dumps(dict(phase_started=False)))
        return
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT,freeze,next(iter(SOURCE)))
    r = run_once(*next(iter(SOURCE.items())),OUT,audit,freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
