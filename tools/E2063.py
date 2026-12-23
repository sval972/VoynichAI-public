"""Test whether exact repeated written forms preserve documented expansion identity."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2056 as calibration, E2031 as replacement, E2053 as packing

known, previous = calibration.known, calibration.previous
base, page, encode = calibration.base, calibration.page, calibration.encode
SOURCE = calibration.SOURCE
OUT = "results/E2063"
REG = "data/metadata/E2063_registration.json"
PROTOCOL = "experiments/E2063_REPEATED_WRITTEN_EXPANSIONS_PROTOCOL.md"
CODE = "tools/E2063.py"
HARD_SECONDS = 220
MARGIN = F(1,50)


def choose_two(n):
    return n*(n-1)//2


def within_cell(rows,audit):
    # Each row is a line index and exact expanded form.
    distribution=Counter(b for _,b in rows)
    same_total=sum(choose_two(k) for k in distribution.values())
    total=choose_two(len(rows))
    pairs=same=near=near_same=0
    if audit:
        for (i,a),(j,b) in combinations(rows,2):
            if i==j:
                continue
            pairs+=1
            same+=int(a==b)
            if abs(i-j)==1:
                near+=1
                near_same+=int(a==b)
    else:
        lines=defaultdict(Counter)
        for i,b in rows:
            lines[i][b]+=1
        same=same_total-sum(choose_two(k) for c in lines.values() for k in c.values())
        pairs=total-sum(choose_two(c.total()) for c in lines.values())
        for i,c in lines.items():
            b=lines.get(i+1)
            if b:
                near+=c.total()*b.total()
                near_same+=sum(k*b[x] for x,k in c.items())
    assert 0<=near_same<=near<=pairs<=total and 0<=near_same<=same<=pairs
    assert 0<=same_total<=total
    return [len(rows),pairs,same,near,near_same,same_total,total]


def preimage_examples(labels):
    out=[]
    for word,expanded in sorted(labels.items()):
        by_page=sorted((label,sorted(evidence.items())) for label,evidence in expanded.items()
                       if len(evidence)>=2)
        if len(by_page)>=2:
            out.append([word,by_page])
    return out


def bounds(ledger,audit):
    weighted={}
    active_cells=active_pairs=active_same=0
    for p,rows in ledger.items():
        near_count=0
        observed=0
        expected=F(0)
        for _,_,(_,all_pairs,_,near,near_same,same_total,total) in rows:
            if not (0<near<total and 0<same_total<total):
                continue
            assert all_pairs>=near
            active_cells+=1
            near_count+=near
            observed+=near_same
            expected+=near*F(same_total,total)
        if near_count:
            active_pairs+=near_count
            active_same+=observed
            weighted[p]=packing.pack((observed-expected)/near_count)
    support=dict(cells=active_cells,near_pairs=active_pairs,observed_same=active_same,
                 pages=len(weighted),passes=active_cells>=30 and active_pairs>=80 and len(weighted)>=15)
    result=dict(status="UNASSESSABLE",support=support)
    if support["passes"]:
        effect=replacement.roles.statistic(weighted,2063000,audit,MARGIN)
        result.update(effect=effect,status=replacement.decision(effect))
    return result


def evaluate(raw,audit,budget,checkpoint,owned):
    counts=Counter()
    hashes=defaultdict(sha256)
    line_indices=defaultdict(dict)
    line_positions=Counter()
    pages=defaultdict(lambda:defaultdict(list))
    preimages=defaultdict(lambda:defaultdict(dict))
    ids=set()
    last=-1
    spans=0
    for i,record in enumerate(raw.splitlines()):
        if i%1024==0:
            checkpoint(dict(stage="SOURCE_ALIGNMENT",records=i))
        row=json.loads(record)
        rid,start=row["record_id"],row["byte_start"]
        assert start>last and rid not in ids
        last=start
        ids.add(rid)
        p=row["page_event_path"] or ""
        line=row["line_event_path"] or ""
        hashes[p].update(record+b"\n")
        if p and line:
            index=line_indices[p].setdefault(line,len(line_indices[p]))
            role=int(line_positions[p,line]>0)
            line_positions[p,line]+=1
        status=row["status"]
        counts[status]+=1
        if status=="excluded":
            assert row["reason"]
            continue
        assert status=="accepted" and p and line
        book=pages[p]
        kind=row["class"]
        counts[kind]+=1
        a,b=row["facs"],row["dipl"]
        assert isinstance(a,str) and isinstance(b,str) and a and b
        if kind!="marked_changed":
            assert kind in ("unchanged","marked_unchanged") and a==b
            continue
        assert a!=b
        assert calibration.spans_of(row,audit)
        spans+=len(row["spans"])
        book[a,role].append((index,b))
        preimages[a][b].setdefault(p,[rid,start])
    ledger={}
    for p,book in sorted(pages.items()):
        cells=[]
        for (a,role),values in book.items():
            if len(values)<2:
                continue
            measures=within_cell(values,audit)
            cells.append([sha256(a.encode()).hexdigest(),role,measures])
        ledger[p]=sorted(cells)
        checkpoint(dict(stage="PAGE_COUNTS",page=p,lines=len(line_indices[p]),
                        candidate_cells=len(cells)))
    repeats=preimage_examples(preimages)
    evidence=[[sha256(a.encode()).hexdigest(),
               [[sha256(b.encode()).hexdigest(),dispositions] for b,dispositions in labels]]
              for a,labels in repeats]
    panel=bounds(ledger,audit)
    def total_at(i):
        return sum(row[i] for cells in ledger.values() for _,_,row in cells)
    totals=dict(pages=len(pages),recorded_line_events=sum(map(len,line_indices.values())),
                marked_spans=spans,
                marked_written_types=len(preimages),
                cross_page_written_types=sum(len(set().union(*(x.keys() for x in z.values())))>=2
                                             for z in preimages.values()),
                multiply_labeled_types=sum(len(z)>=2 for z in preimages.values()),
                repeated_conflict_types=len(evidence),
                expanded_conflict_labels=sum(len(z) for _,z in evidence),
                cross_line_pairs=total_at(1),cross_line_disagree=total_at(1)-total_at(2),
                adjacent_pairs=total_at(3),adjacent_disagree=total_at(3)-total_at(4),
                pages_with_cross_line_disagreement=sum(any(q[1]>q[2] for _,_,q in rows)
                                                      for rows in ledger.values()))
    if not owned:
        assert dict(counts)==known.hist.EXPECTED and len(pages)==123 and spans==21615
    confirmed=len(evidence)>0
    outcome="/".join(("MULTIPLE_EXPANSIONS" if confirmed else "NO_REPLICATED_CONFLICT",panel["status"]))
    return dict(outcome=outcome,totals=totals,association=panel,replicated_conflicts=evidence,
                ledger=ledger,source_counts=dict(counts),identity={p:h.hexdigest() for p,h in hashes.items()},
                protected_access=False)


def fixture():
    i=0
    for p in range(36):
        event=f"owned-{p:02d}"
        for l,b in enumerate(("st","st","st","mn","mn","mn")):
            if l==3:
                excluded=previous.plain(event,"excluded-line",i,"not-scored")
                yield excluded | dict(status="excluded",reason="owned excluded row")
                i+=1
            line=f"own-{l:02d}"
            yield previous.plain(event,line,i,"common")
            i+=1
            for _ in range(4):
                yield known.prior.example(event,line,i,["a","c"],[("b",b)])
                i+=1
            yield known.prior.example(event,line,i,["q","z"],[("s","ts")])
            i+=1


def qualify():
    rows=[(0,"foo"),(0,"bar"),(1,"foo"),(1,"foo"),(3,"bar")]
    a=within_cell(rows,False)
    assert a==within_cell(rows,True)==[5,8,3,4,2,4,10]
    assert within_cell([(0,"a"),(0,"b")],True)==[2,0,0,0,0,0,1]
    assert preimage_examples({"x":{"a":{"0":1,"1":2},"b":{"1":4}}})==[]
    assert len(preimage_examples({"x":{"a":{"0":1,"1":2},"b":{"0":3,"1":4}}}))==1
    assert bounds({},True)["status"]=="UNASSESSABLE"
    values={str(p):[["x",1,[6,15,6,5,4,6,15]]] for p in range(30)}
    assert bounds(values,False)==bounds(values,True)
    assert bounds(values,True)["status"]=="POSITIVE"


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
        assert a["outcome"]=="MULTIPLE_EXPANSIONS/POSITIVE"
        assert a["totals"]["repeated_conflict_types"]==1 and a["totals"]["pages"]==36
        assert a["totals"]["pages_with_cross_line_disagreement"]==36
        assert a["source_counts"]["excluded"]==36 and a["totals"]["recorded_line_events"]==252
        assert a["totals"]["adjacent_disagree"]==0
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["separate reconstruction of annotated abbreviated and expanded forms",
            "explicit occurrence enumeration, exact conditional probability, recurring and singleton label checks",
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
