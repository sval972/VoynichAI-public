"""Measure order-cost changes after width-preserving documented expansions."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2056 as calibration, E2031 as replacement, E2053 as packing, E2067 as seeds

known, previous = calibration.known, calibration.previous
base, page, encode = calibration.base, calibration.page, calibration.encode
SOURCE = calibration.SOURCE
OUT = "results/E2069"
REG = "data/metadata/E2069_registration.json"
PROTOCOL = "experiments/E2069_WIDTH_CONTROL_ORDER_PROTOCOL.md"
CODE = "tools/E2069.py"
HARD_SECONDS = 220
MARGIN = F(1,100)
STAGES = ('WRITTEN','SAME_WIDTH','EXPANDED')
CONTRASTS = (('SAME_WIDTH_WRITTEN',1,0),('EXPANDED_WRITTEN',2,0),('EXPANDED_SAME_WIDTH',2,1))


def source_rows(raw,audit,budget,checkpoint):
    pages=defaultdict(list)
    line_index=defaultdict(dict)
    counts=Counter()
    identities=defaultdict(sha256)
    seen=set()
    previous=-1
    changes=Counter()
    for j,record in enumerate(raw.splitlines()):
        if j%1024==0:
            checkpoint(dict(stage="CHECKED_ALIGNMENT",records=j))
        row=json.loads(record)
        rid,offset=row["record_id"],row["byte_start"]
        assert offset>previous and rid not in seen
        previous=offset
        seen.add(rid)
        event=row["page_event_path"] or ""
        line=row["line_event_path"] or ""
        identities[event].update(record+b"\n")
        if event and line:
            index=line_index[event].setdefault(line,len(line_index[event]))
        status=row["status"]
        counts[status]+=1
        if status=="excluded":
            assert row["reason"]
            continue
        assert status=="accepted" and event and line
        written,expanded=row["facs"],row["dipl"]
        counts[row["class"]]+=1
        if row["class"]=="marked_changed":
            assert calibration.spans_of(row,audit) and written!=expanded
            changes["spans"]+=len(row["spans"])
            changes["same_width" if len(written)==len(expanded) else "changed_width"]+=1
        else:
            assert row["class"]=="unchanged" and written==expanded and not row["spans"]
        assert written and expanded
        pages[event].append((index,offset,rid,written,expanded))
        budget()
    return pages,dict(counts),dict(changes),{p:h.hexdigest() for p,h in identities.items()}


def layer_words(w,d):
    return w,(d if len(w)==len(d) else w),d


def direction(rows,audit,budget):
    if audit:
        first={w:i for i,(_,w) in reversed(list(enumerate(rows)))}
        nodes=sorted(first,key=first.get)
        positions=[first[w] for w in nodes]
    else:
        first={}
        for i,(_,w) in enumerate(rows):
            first.setdefault(w,i)
        nodes=list(first)
        positions=list(first.values())
    lines=[rows[i][0] for i in positions]
    assert lines==sorted(lines) and positions==sorted(positions)
    edges=seeds.GRAPH.edges({i:tuple(w) for i,w in enumerate(nodes)},audit,budget)
    roots=seeds.seed_roots(lines,edges,set(),audit)
    proof=sha256(encode(dict(positions=positions,edges=sorted(edges),roots=roots))).hexdigest()
    return dict(types=len(nodes),edges=len(edges),minima=list(map(len,roots)),proof=proof)


def compare_page(rows,audit,budget):
    orders=sorted(rows)
    no_reorder=all(x[1]==y[1] for x,y in zip(rows,orders,strict=True))
    terms=[[] for _ in STAGES]
    width_same=width_change=0
    positions=[]
    for lineno,offset,rid,w,d in orders:
        forms=layer_words(w,d)
        assert len(forms[0])==len(forms[1])
        width_same+=int(w!=forms[1])
        width_change+=int(forms[1]!=forms[2])
        positions.append((lineno,offset,rid,len(w),len(d)))
        for seq,word in zip(terms,forms,strict=True):
            seq.append((lineno,word))
    return dict(accepted=len(orders),same_width=width_same,changed_width=width_change,
                archive_order_preserved=no_reorder,positions_sha=sha256(encode(positions)).hexdigest(),
                layers={k:direction(x,audit,budget) for k,x in zip(STAGES,terms,strict=True)})


def cost(stage):
    a,_,b=stage["minima"]
    return b-a


def assessment(ledger,audit):
    metrics={}
    nwords=sum(row["accepted"] for row in ledger.values())
    totals={}
    for stage in STAGES:
        totals[stage]=dict(
            types=sum(row["layers"][stage]["types"] for row in ledger.values()),
            edges=sum(row["layers"][stage]["edges"] for row in ledger.values()),
            totals=[sum(row["layers"][stage]["minima"][i] for row in ledger.values()) for i in range(3)])
    for i,(name,left,right) in enumerate(CONTRASTS):
        a,b=STAGES[left],STAGES[right]
        eligible={p:z for p,z in ledger.items() if z["same_width"]+z["changed_width"]}
        if left==1:
            responsive={p:z for p,z in eligible.items() if z["same_width"]}
        elif right==1:
            responsive={p:z for p,z in eligible.items() if z["changed_width"]}
        else:
            responsive=eligible
        support=dict(pages=len(ledger),intervention_pages=len(responsive),
                     intervention_slots=sum(z["same_width"] if left==1 else z["changed_width"] if right==1
                                            else z["same_width"]+z["changed_width"] for z in responsive.values()))
        ok=support["pages"]>=40 and support["intervention_pages"]>=30 and support["intervention_slots"]>=200
        record=metrics[name]=dict(support=support|dict(passes=ok),status="UNASSESSABLE")
        counts=[cost(row["layers"][a])-cost(row["layers"][b]) for row in ledger.values()]
        record["exact_delta"]=sum(counts)
        if ok:
            sample={p:packing.pack(F(cost(z["layers"][a])-cost(z["layers"][b]),z["accepted"]))
                    for p,z in ledger.items()}
            effect=calibration.previous.roles.statistic(sample,2069000+i,audit,MARGIN)
            record.update(effect=effect,status=calibration.previous.edits.decision(effect))
    return dict(pages=len(ledger),accepted=nwords,stage_totals=totals,contrasts=metrics,
                changed_source_line_sequence_pages=sum(not z["archive_order_preserved"] for z in ledger.values()))


def evaluate(raw,audit,budget,checkpoint,owned):
    pages,counts,changes,identities=source_rows(raw,audit,budget,checkpoint)
    book={}
    for p,rows in sorted(pages.items()):
        row=book[p]=compare_page(rows,audit,budget)
        checkpoint(dict(stage="PAGE_COMPLETE",page=p,words=row["accepted"],
                        same_width=row["same_width"],changed_width=row["changed_width"]))
        budget()
    assert sum(r["accepted"] for r in book.values())==counts["accepted"]
    assert sum(r["same_width"] for r in book.values())==changes["same_width"]
    assert sum(r["changed_width"] for r in book.values())==changes["changed_width"]
    if not owned:
        assert dict(counts)==known.hist.EXPECTED and len(pages)==123
        assert changes==dict(same_width=12346,changed_width=8929,spans=21615)
    result=assessment(book,audit)
    return dict(outcome=result["contrasts"]["SAME_WIDTH_WRITTEN"]["status"],panel=result,
                changes=changes,ledger=book,source_counts=dict(counts),identity=identities,
                protected_access=False)


def fixture():
    i=0
    for p in range(45):
        event=f"owned-page-{p:02d}"
        for l,s in enumerate(("aaa","abb","aab","ddd")):
            for j in range(8 if l in (2,3) else 1):
                line=f"line-{int(l>1)}"
                if s in ("aab","ddd"):
                    target="zzz" if s=="aab" else "dddd"
                    yield known.prior.example(event,line,i,["",""],[(s,target)])
                else:
                    yield previous.plain(event,line,i,s)
                i+=1


def qualify():
    page=[(0,0,"a","aaa","aaa"),(0,1,"b","abb","abb"),
          (1,2,"c","aab","zzz"),(1,3,"d","ddd","dddd")]
    a=compare_page(page,False,lambda:None)
    assert a==compare_page(page,True,lambda:None)
    assert a["same_width"]==1 and a["changed_width"]==1
    assert a["layers"]["WRITTEN"]["minima"]==[2,3,3]
    assert a["layers"]["SAME_WIDTH"]["minima"]==[4,4,4]==a["layers"]["EXPANDED"]["minima"]
    assert assessment({},False)["contrasts"]["SAME_WIDTH_WRITTEN"]["status"]=="UNASSESSABLE"
    dense=[(i//16, i, str(i), f"a{i:04d}b", f"q{i:04d}r") for i in range(512)]
    a=compare_page(dense,True,lambda:None)
    assert a["same_width"]==512 and a["accepted"]==512 and len(encode(a))<4096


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
        assert a["outcome"]=="NEGATIVE" and a["panel"]["pages"]==45
        assert a["changes"]["same_width"]==360 and a["changes"]["changed_width"]==360
        assert a["panel"]["contrasts"]["SAME_WIDTH_WRITTEN"]["exact_delta"]==-45
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["source-exact documented forms and preserved width at every partial intervention",
            "known difference in exact page, line and token root minima; dense audit envelope",
            "complete original invented producer and audited route"]))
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
