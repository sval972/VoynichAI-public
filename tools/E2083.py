"""Measure exact archival repeats under documented width-neutral expansion."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2075 as historical, E2079 as sequence

known,previous=historical.known,historical.previous
base,page,encode=historical.base,historical.page,historical.encode
roles=historical.roles
SOURCE=historical.SOURCE
OUT="results/E2083"
REG="data/metadata/E2083_registration.json"
PROTOCOL="experiments/E2083_FIXED_WIDTH_REPEAT_INTERVENTION_PROTOCOL.md"
CODE="tools/E2083.py"
HARD_SECONDS=220
MARGIN=F(5,1000)
STRATA=("WITHIN_LINE","ADJACENT_ARCHIVED_LINE","OTHER_CROSS_LINE")


def record_repeats(rows,audit):
    summary={k:[0]*8 for k in STRATA}
    if audit:
        by_role=defaultdict(list)
        for row in rows:
            by_role[row[2]].append(row)
        pairs=(pair for lane in by_role.values() for pair in zip(lane,lane[1:]))
    else:
        def rolling():
            previous_row={}
            for r in rows:
                role=r[2]
                if role in previous_row:
                    yield previous_row[role],r
                previous_row[role]=r
        pairs=rolling()
    check=defaultdict(int)
    for old,new in pairs:
        assert old[0]<new[0] and old[2]==new[2]
        d=new[3]-old[3]
        assert d>=0
        mode=STRATA[min(d,2)]
        original=int(old[4]==new[4])
        expanded=int(old[5]==new[5])
        changed=int(old[4]!=old[5] or new[4]!=new[5])
        assert changed or original==expanded
        k=4*changed+2*original+expanded
        summary[mode][k]+=1
        check[old[2]]+=1
    roster=Counter(row[2] for row in rows)
    assert all(check[k]==n-1 for k,n in roster.items())
    assert sum(map(sum,summary.values()))==len(rows)-len(roster)
    return summary,dict(sorted(roster.items()))


def page_record(lines,audit):
    rows=[]
    counts=Counter()
    sequence_order=sorted(lines,key=lambda k:lines[k][0][0])
    for rank,line in enumerate(sequence_order):
        source=lines[line]
        counts["records"]+=len(source)
        if any(a[2] is None for a in source):
            counts["has_excluded"]+=1
            continue
        if len(source)<4:
            counts["short"]+=1
            continue
        counts["admitted_lines"]+=1
        counts["first_words"]+=1
        counts["admitted_words"]+=len(source)
        for i,(start,rid,pair) in enumerate(source[1:],1):
            a,b=pair
            assert len(a)==len(b)
            role=sequence.prior.whole.prior.prefix.role(i,len(source))
            rows.append((start,rid,role,rank,a,b))
        counts["treated_words"]+=sum(a!=b for _,_,(a,b) in source[1:])
    rows.sort()
    a,b=record_repeats(rows,audit)
    proof=sha256(encode([(r[0],r[1],r[2],r[3],len(r[4])) for r in rows])).hexdigest()
    assert counts["admitted_words"]-counts["first_words"]==len(rows)
    return dict(lines=len(lines),counts=dict(counts),strata=a,role_slots=b,proof=proof)


def summarize(ledger,scope,audit,seed):
    actual={}
    total=[0]*8
    for p,row in ledger.items():
        cases=(row["strata"].values() if scope=="ALL" else (row["strata"][scope],))
        z=[sum(nums) for nums in zip(*cases,strict=True)]
        if sum(z):
            actual[p]=z
            total=[a+b for a,b in zip(total,z,strict=True)]
    pairs=sum(total)
    moved=total[5]+total[6]
    changed_pages=sum(r[5]+r[6]>0 for r in actual.values())
    support=dict(pairs=pairs,events=len(actual),changed=moved,changed_events=changed_pages)
    supported=pairs>=1000 and len(actual)>=30 and moved>=35 and changed_pages>=12
    out=dict(status="UNASSESSABLE",support=support|dict(passes=supported),cells=total,
             observed=[float(sum(F(sum(z[j] for j in indexes),sum(z)) for z in actual.values())/len(actual))
                       if actual else None for indexes in ((2,3,6,7),(1,3,5,7))])
    if supported:
        values={}
        for p,z in actual.items():
            score=F(z[5]-z[6],sum(z))
            values[p]=[score,score]
        effect=roles.statistic(values,seed,audit,MARGIN)
        out.update(effect=effect,status=historical.previous_study.replacement.decision(effect))
    return out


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
        ledger[p]=page_record(rows,audit)
        checkpoint(dict(stage="PAGE_COMPLETE",page=p,lines=len(rows),admitted=ledger[p]["counts"].get("admitted_lines",0)))
    history={k:census[k] for k in known.hist.EXPECTED}
    assert sum(r["counts"]["records"] for r in ledger.values())+unassigned.total()==len(seen)
    if not owned:
        assert history==known.hist.EXPECTED
        assert sum(z["lines"] for z in ledger.values())==3929
        assert sum(z["counts"].get("admitted_lines",0) for z in ledger.values())==1689
        assert (census["width_preserving"],census["width_changing"])==(5900,15375)
    panels={k:summarize(ledger,k,audit,2083000+10*i) for i,k in enumerate(("ALL",*STRATA))}
    return dict(outcome=panels["ALL"]["status"],panels=panels,ledger=ledger,
                source_counts=dict(census),unassigned=dict(unassigned),protected_access=False)


def qualify():
    rows=[(i,str(i),"ONE",rank,w,n) for i,(rank,w,n) in enumerate(
        ((0,"abc","abc"),(0,"abc","abd"),(1,"abd","abd"),(4,"abc","abc")),1)]
    a=record_repeats(rows,False)
    assert a==record_repeats(rows,True)
    assert a[0]["WITHIN_LINE"][6]==1 and a[0]["ADJACENT_ARCHIVED_LINE"][5]==1
    assert a[0]["OTHER_CROSS_LINE"][0]==1
    gaps={str(i):[(i,str(i),None)] for i in range(4)}
    got=page_record(gaps,True)
    assert got["counts"]["has_excluded"]==4 and sum(map(sum,got["strata"].values()))==0


def fixture():
    i=0
    for p in range(48):
        title=f"owned-{p:02d}"
        for l in range(20):
            line=f"line-{l:02d}"
            yield previous.plain(title,line,i,"primus")
            i+=1
            if l%2==0:
                yield known.prior.example(title,line,i,["a","z"],[("x","y")])
            else:
                yield previous.plain(title,line,i,"ayz")
            i+=1
            for word in ("abdus","moran","tractum","stilus"):
                yield previous.plain(title,line,i,word)
                i+=1
            yield known.prior.example(title,line,i,["ab","d"],[("c","qe")])
            i+=1
            if l in (3,4):
                yield previous.plain(title,line,i,"optional")|dict(status="excluded",reason="owned line exclusion")
                i+=1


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




def owned():
    out=OUT+"/owned/"+str(time.time_ns())
    base.write(out+"/started.json",dict(source_payload_reads=0))
    try:
        qualify()
        path=out+"/invented.jsonl.gz"
        with gzip.open(ROOT/path,"xb") as f:
            for r in fixture():
                f.write(encode(r))
        digest=base.sha(path)
        run_once(path,digest,out,False,"0"*40,True)
        verify_producer_receipt(out,"0"*40,path)
        receipt=run_once(path,digest,out,True,"0"*40,True)
        assert receipt["status"]=="AUDIT_PASS"
        a=base.readgz(out+"/producer.json.gz")
        assert a["outcome"]=="POSITIVE" and a["source_counts"]["excluded"]==96
        assert a["panels"]["OTHER_CROSS_LINE"]["cells"][5]>0
        assert a["panels"]["ALL"]["cells"][6]==0
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["written to expanded equality gain and loss at fixed width",
            "unchanged wider expansions, preserved gap and original role cohort",
            "normal producer, direct indexing audit and complete paired archive receipts"]))
    print(out+"/qualification.json")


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
