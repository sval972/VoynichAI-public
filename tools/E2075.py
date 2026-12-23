"""Measure mirrored root gaps after documented width-preserving expansion."""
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

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2063 as previous_study

known,previous=previous_study.known,previous_study.previous
base,page,encode=previous_study.base,previous_study.page,previous_study.encode
roles=previous_study.replacement.roles
SOURCE=previous_study.SOURCE
OUT="results/E2075"
REG="data/metadata/E2075_registration.json"
PROTOCOL="experiments/E2075_PAIRED_HISTORICAL_EDGE_PROTOCOL.md"
CODE="tools/E2075.py"
HARD_SECONDS=220
MARGIN=F(2,100)
VIEWS=("ALL_PAIRED","BIJECTIVE_PAIRED")
AXES=("BEGINNING","ENDING")
TESTS=("WRITTEN","EXPANDED","CHANGE")


def choose_two(n):
    return n*(n-1)//2


def family(rows,beginning,audit,budget):
    if audit:
        labels=[[i for i in range(len(rows))] for _ in range(2)]
        counts=[0]*3
        for j,record in enumerate(rows):
            if j%64==0:
                budget()
            for i,previous_row in enumerate(rows[:j]):
                found=[]
                for r,(left,right) in enumerate(zip(previous_row,record,strict=True)):
                    equal=len(left)==len(right)
                    if equal:
                        equal=(left[2:]==right[2:] if beginning else left[:-2]==right[:-2])
                    if equal:
                        labels[r][j]=min(labels[r][j],i)
                        counts[r]+=1
                    found.append(equal)
                counts[2]+=all(found)
    else:
        def class_labels(words):
            representatives={}
            return [representatives.setdefault((len(w),w[2:] if beginning else w[:-2]),i)
                    for i,w in enumerate(words)]
        labels=[class_labels(side) for side in zip(*rows,strict=True)] if rows else [[],[]]
        counts=[sum(choose_two(n) for n in Counter(seq).values())
                for seq in (*labels,list(zip(*labels,strict=True)))]
        budget()
    roots=[len(set(layer)) for layer in labels]
    assert 0<=counts[2]<=min(counts[:2])<=max(counts[:2])<=choose_two(len(rows))
    proof=sha256(encode(labels)).hexdigest()
    return dict(roots=roots,contacts=counts,
                shared_label_digest=proof)


def paired_scopes(counter,audit,budget):
    types=sorted(counter)
    left,right=[Counter(record[i] for record in types) for i in range(2)]
    injective=[(a,b) for a,b in types if left[a]==right[b]==1]
    results={}
    for k,rows in zip(VIEWS,(types,injective),strict=True):
        changed=sum(a!=b for a,b in rows)
        info={axis:family(rows,i==0,audit,budget) for i,axis in enumerate(AXES)}
        if not changed:
            assert all(r["roots"][0]==r["roots"][1] and r["contacts"][0]==r["contacts"][1]==r["contacts"][2]
                       for r in info.values())
        results[k]=dict(types=len(rows),changed_types=changed,
                        occurrences=sum(counter[q] for q in rows),directions=info,
                        source_signature_sha256=sha256(encode([(a,b,counter[a,b]) for a,b in rows])).hexdigest())
    return results


def effects(ledger,scope,audit,seed):
    rows={p:b["scopes"][scope] for p,b in ledger.items() if b["scopes"][scope]["types"]}
    n=sum(r["types"] for r in rows.values())
    changed=sum(r["changed_types"] for r in rows.values())
    changed_pages=sum(r["changed_types"]>0 for r in rows.values())
    switch_pages=sum(any(r["contacts"][0]+r["contacts"][1]>2*r["contacts"][2]
                         for r in z["directions"].values()) for z in rows.values())
    support=dict(types=n,pages=len(rows),changed=changed,changed_pages=changed_pages,switch_pages=switch_pages)
    passes=len(rows)>=40 and changed>=250 and changed_pages>=30 and switch_pages>=25
    totals={q:{k:[sum(z["directions"][q][k][i] for z in rows.values())
                         for i in range(2 if k=="roots" else 3)] for k in ("roots","contacts")}
             for q in AXES}
    tests={}
    if passes:
        scores={}
        for p,z in rows.items():
            h,t=(z["directions"][axis]["roots"] for axis in AXES)
            first,last=(F(a-b,z["types"]) for a,b in zip(t,h,strict=True))
            scores[p]=[first,last,last-first]
        for j,k in enumerate(TESTS):
            known_points={p:[z[j],z[j]] for p,z in scores.items()}
            estimate=roles.statistic(known_points,seed,audit,MARGIN)
            tests[k]=dict(effect=estimate,status=previous_study.replacement.decision(estimate))
    return dict(totals=totals,support=support|dict(passes=passes),tests=tests)


def outcome(panel):
    return {"POSITIVE":"EXPANSION_INCREASES_BEGINNING_ADVANTAGE",
            "NEGATIVE":"EXPANSION_DECREASES_BEGINNING_ADVANTAGE",
            "EQUIVALENT":"SMALL_REPRESENTATION_CHANGE",
            "OPEN":"OPEN","UNASSESSABLE":"UNASSESSABLE"}[
                panel["tests"].get("CHANGE",{"status":"UNASSESSABLE"})["status"]]


def evaluate(raw,audit,budget,checkpoint,owned):
    counts=Counter()
    page_rows=defaultdict(Counter)
    page_types=defaultdict(Counter)
    hashes=defaultdict(sha256)
    identities=set()
    last=-1
    spans=0
    for i,record in enumerate(raw.splitlines()):
        if i%1024==0:
            checkpoint(dict(stage="SOURCE_ALIGNMENT",records=i))
        row=json.loads(record)
        rid,start=row["record_id"],row["byte_start"]
        assert start>last and rid not in identities
        last=start
        identities.add(rid)
        p=row["page_event_path"] or ""
        line=row["line_event_path"] or ""
        hashes[p].update(record+b"\n")
        status=row["status"]
        counts[status]+=1
        if status=="excluded":
            assert row["reason"]
            page_rows[p]["excluded"]+=1
            continue
        assert status=="accepted" and p and line
        kind=row["class"]
        counts[kind]+=1
        a,b=row["facs"],row["dipl"]
        assert isinstance(a,str) and isinstance(b,str) and a and b
        if kind=="marked_changed":
            assert a!=b and previous_study.calibration.spans_of(row,audit)
            spans+=len(row["spans"])
        else:
            assert kind in ("unchanged","marked_unchanged") and a==b
        book=page_rows[p]
        book["accepted"]+=1
        if len(a)!=len(b):
            assert kind=="marked_changed"
            book["width_change"]+=1
        else:
            book["equal_width_changed"]+=int(a!=b)
            if len(a)<3:
                book["under_three"]+=1
            else:
                book["eligible"]+=1
                book["eligible_changed"]+=int(a!=b)
                page_types[p][a,b]+=1

    ledger={}
    pages=0
    for p,book in sorted(page_rows.items()):
        assert hashes[p].digest_size==32
        if book["accepted"]:
            pages+=1
        assert book["accepted"]==book["width_change"]+book["under_three"]+book["eligible"]
        assert page_types[p].total()==book["eligible"]
        ledger[p]=dict(census=dict(book),scopes=paired_scopes(page_types[p],audit,budget),
                       identity_sha256=hashes[p].hexdigest())
        checkpoint(dict(stage="PAGE_COMPLETE",page=p,census=dict(book)))
    if not owned:
        assert dict(counts)==known.hist.EXPECTED and pages==123 and spans==21615
    panels={scope:effects(ledger,scope,audit,2075000+100*i) for i,scope in enumerate(VIEWS)}
    return dict(outcome=outcome(panels[VIEWS[0]]),panels=panels,ledger=ledger,
                source_counts=dict(counts),pages_with_accepted=pages,documented_spans=spans,
                protected_access=False)


def fixture():
    i=0
    for p in range(48):
        title=f"owned-{p:02d}"
        if p%4==0:
            yield previous.plain(title,"line-a",i,"unscored")|dict(status="excluded",reason="owned exclusion")
            i+=1
        for j,c in enumerate("defghijklmnopqr"):
            for _ in range(12):
                yield known.prior.example(title,f"line-{j:02d}",i,["","c"+c+"w"],[("ab",c+"s")])
                i+=1
        for w in ("zzzz","yyyy","xxxx","ko","lmn"):
            yield previous.plain(title,"line-b",i,w)
            i+=1
        yield known.prior.example(title,"line-c",i,["k","mn"],[("a","uv")])
        i+=1
        yield known.prior.example(title,"line-c",i,["","z"],[("u","t")])
        i+=1


def qualify():
    rows=[("abcde","fbcde"),("abcef","gbcef"),("lmnop","lmnop")]
    original=set(rows)
    flipped=[(b,a) for a,b in rows]
    for axis in (False,True):
        assert family(rows,axis,False,lambda:None)==family(rows,axis,True,lambda:None)
        data=family(rows,axis,True,lambda:None)
        reverse=family(flipped,axis,False,lambda:None)
        assert data["roots"]==reverse["roots"][::-1]
        assert data["contacts"]==reverse["contacts"][:2][::-1]+reverse["contacts"][2:]
        assert data["roots"]==([3,3] if axis else [2,3])
        move=str.maketrans("abcdefghijklmnopqrstuvwxyz","yzabcdefghijklmnopqrstuvwx")
        same=[(a,a.translate(move)) for a,_ in rows]
        assert family(same,axis,True,lambda:None)["roots"][0]==family(same,axis,True,lambda:None)["roots"][1]
    assert set(rows)==original
    alias=paired_scopes(Counter({("abc","xyz"):3,("abc","azx"):4,("qer","qer"):2}),False,lambda:None)
    assert alias[VIEWS[0]]["types"]==3 and alias[VIEWS[1]]["types"]==1
    assert alias[VIEWS[1]]["occurrences"]==2 and alias[VIEWS[1]]["changed_types"]==0
    assert not effects({},VIEWS[0],True,7)["support"]["passes"]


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
        assert a["outcome"]=="EXPANSION_INCREASES_BEGINNING_ADVANTAGE"
        assert all(q["tests"]["CHANGE"]["status"]=="POSITIVE" for q in a["panels"].values())
        assert a["source_counts"]["excluded"]==12 and a["pages_with_accepted"]==48
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["known effect of equal-width marked rewrites and bijective relabeling invariance",
            "pairwise partitions and intersections, reversed effect, literal aliases and missing support",
            "complete inventoried producer and auditor paths, source classes and both outcomes"]))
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
