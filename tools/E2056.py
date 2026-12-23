"""Calibrate a separated-edit screen against two separately documented spans."""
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
from tools import E2055 as native, E2050 as historical, E2053 as packing

known, previous = historical.known, historical.previous
base, page, encode = historical.base, historical.page, historical.encode
SOURCE = historical.SOURCE
OUT = "results/E2056"
REG = "data/metadata/E2056_registration.json"
PROTOCOL = "experiments/E2056_DOCUMENTED_TWO_SITE_PROTOCOL.md"
CODE = "tools/E2056.py"
HARD_SECONDS = 220
TRUTHS = ("DUAL_SEPARATE","DUAL_TOUCHING","SINGLE_NARROW","SINGLE_BROAD","OTHER")


def spans_of(row,audit):
    outside = row["outside_chunks"]
    spans = row["spans"]
    assert len(outside)==len(spans)+1 and spans
    layers = [[s[k]["text"] for s in spans] for k in ("facs","dipl")]
    assert all(z for side in layers for z in side)
    altered = []
    if audit:
        for k,words in zip(("facs","dipl"),layers,strict=True):
            rebuilt = outside[0] + "".join(w+c for w,c in zip(words,outside[1:],strict=True))
            assert rebuilt==row[k]
        for j,s in enumerate(spans):
            a,b=(s[k]["text"] for k in ("facs","dipl"))
            if a==b:
                continue
            location=sum(map(len,outside[:j+1]))+sum(map(len,layers[0][:j]))
            assert row["facs"][location:location+len(a)]==a
            altered.append([location,len(a),len(b),bool(len(a)==1 and len(b)==2 and a not in b)])
    else:
        at_a=at_b=len(outside[0])
        assert row["facs"][:at_a]==row["dipl"][:at_b]==outside[0]
        for j,(a,b) in enumerate(zip(*layers,strict=True)):
            assert row["facs"][at_a:at_a+len(a)]==a and row["dipl"][at_b:at_b+len(b)]==b
            if a!=b:
                altered.append([at_a,len(a),len(b),bool(len(a)==1 and len(b)==2 and a not in b)])
            chunk=outside[j+1]
            at_a+=len(a)
            at_b+=len(b)
            assert row["facs"][at_a:at_a+len(chunk)]==row["dipl"][at_b:at_b+len(chunk)]==chunk
            at_a+=len(chunk)
            at_b+=len(chunk)
        assert at_a==len(row["facs"]) and at_b==len(row["dipl"])
    assert altered
    return altered


def pair_sites(a,b,audit):
    paths=[]
    for j,k in combinations(range(len(a)),2):
        if k-j<2:
            continue
        fragment1=b[j:j+2]
        fragment2=b[k+1:k+3]
        if a[j] in fragment1 or a[k] in fragment2:
            continue
        if audit:
            valid=a[:j]+fragment1+a[j+1:k]+fragment2+a[k+1:]==b
        else:
            valid=(a[:j],a[j+1:k],a[k+1:])==(b[:j],b[j+2:k+1],b[k+3:])
        if valid:
            paths.append([j,k])
    return paths


def disposition(row,audit):
    a,b=row["facs"],row["dipl"]
    changes=spans_of(row,audit)
    if len(b)!=len(a)+2:
        return None,len(row["spans"])
    gold=None
    if len(changes)==1:
        kind="SINGLE_NARROW" if changes[0][1]<=3 else "SINGLE_BROAD"
    elif len(changes)==2 and all(z[3] for z in changes):
        j,k=[z[0] for z in changes]
        gold=[j,k]
        kind="DUAL_SEPARATE" if k-j>=2 else "DUAL_TOUCHING"
    else:
        kind="OTHER"
    paths=pair_sites(a,b,audit)
    mode=native.MODES[native.classify(a,b,audit)]
    if kind=="DUAL_SEPARATE":
        assert gold in paths
    if kind in ("SINGLE_NARROW","DUAL_TOUCHING"):
        assert mode!="SEPARATED"
    if mode=="SEPARATED":
        assert paths
    return [kind,mode,len(a),changes,gold,paths],len(row["spans"])


def assessment(ledger,audit):
    table={k:dict.fromkeys(native.MODES,0) for k in TRUTHS}
    duals, unique = {}, {}
    all_dual=hits=unique_count=0
    for p, book in sorted(ledger.items()):
        top=hit=complete=0
        for truth,mode,_,_,gold,paths in book.values():
            table[truth][mode]+=1
            if truth=="DUAL_SEPARATE":
                top+=1
                hit+=int(mode=="SEPARATED")
                complete+=int(mode=="SEPARATED" and paths==[gold])
        if top:
            duals[p]=packing.pack(F(hit,top)-F(1,2))
            unique[p]=packing.pack(F(complete,top)-F(1,2))
            all_dual+=top
            hits+=hit
            unique_count+=complete
    size=len(duals)
    result=dict(status="UNASSESSABLE",dual_queries=all_dual,pages=size,detected=hits,
                detected_unique=unique_count,table=table,support_passes=all_dual>=30 and size>=15)
    if size:
        result["coverage"] = dict(detection=float(F(1,2)+sum(sum(row) for row in duals.values())/(2*size)),
                                  unique=float(F(1,2)+sum(sum(row) for row in unique.values())/(2*size)))
    if result["support_passes"]:
        effects = {k:previous.roles.statistic(values,2056000+i,audit,F(1,20))
                   for i,(k,values) in enumerate((("detection",duals),("unique",unique)))}
        result.update(status=previous.edits.decision(effects["detection"]),effects=effects)
    return result


def evaluate(raw,audit,budget,checkpoint,owned):
    records=defaultdict(dict)
    manifest=defaultdict(sha256)
    counts=Counter()
    prior=-1
    ids=set()
    aligned_spans=0
    marked_plus_two=0
    for i,line in enumerate(raw.splitlines()):
        if i%1024==0:
            checkpoint(dict(stage="CHECKED_ALIGNMENT",records=i))
        row=json.loads(line)
        rid,start=row["record_id"],row["byte_start"]
        assert start>prior and rid not in ids
        ids.add(rid)
        prior=start
        p=row["page_event_path"] or ""
        manifest[p].update(line+b"\n")
        status=row["status"]
        counts[status]+=1
        if status=="excluded":
            assert row["reason"]
            continue
        assert status=="accepted" and p and row["line_event_path"]
        kind=row["class"]
        counts[kind]+=1
        if kind=="marked_changed":
            outcome,n=disposition(row,audit)
            aligned_spans+=n
            if outcome is not None:
                marked_plus_two+=1
                records[p][sha256(encode([rid,start])).hexdigest()]=outcome
        else:
            assert kind=="unchanged" and row["facs"]==row["dipl"] and not row["spans"]
    budget()
    if not owned:
        assert dict(counts)==known.hist.EXPECTED and aligned_spans==21615
    result=assessment(records,audit)
    assert sum(sum(r.values()) for r in result["table"].values())==marked_plus_two
    return dict(outcome=result["status"],panel=result,ledger=records,source_counts=dict(counts),
                identity={p:h.hexdigest() for p,h in manifest.items()},spans=aligned_spans,
                width_plus_two=marked_plus_two,protected_access=False)


def fixture():
    i=0
    for p in range(40):
        event=f"owned-page-{p}"
        for chunks,pairs in (
            (["","bcd",""],[("a","xx"),("e","yy")]),
            (["","bcd",""],[("a","xx"),("e","yy")]),
            (["","bcd",""],[("a","xx"),("e","yy")]),
            (["","b","de"],[("a","xx"),("c","yy")]),
            (["","","cde"],[("a","xx"),("b","yy")]),
            (["",""],[("abcde","xxbcdyy")]),
            (["a","e"],[("bcd","xxyyz")]),
            (["a","c"],[("b","pq")]),
        ):
            yield known.prior.example(event,f"owned-line-{p}",i,chunks,pairs)
            i+=1
        yield previous.plain(event,f"owned-line-{p}",i,"abcde")
        i+=1


def qualify():
    assert pair_sites("abcde","xxbcdyy",True)==[[0,4]]
    assert pair_sites("abcde","xxbcdyy",False)==[[0,4]]
    for mode in (False,True):
        assert not assessment({},mode)["support_passes"]
        for row,cls in (
            (["DUAL_SEPARATE","SEPARATED",5,[],[0,4],[[0,4]]],"POSITIVE"),
            (["DUAL_SEPARATE","NARROW",5,[],[0,2],[[0,2]]],"NEGATIVE"),
        ):
            cases={str(p):{str(i):row for i in range(4)} for p in range(20)}
            q=assessment(cases,mode)
            assert q["status"]==cls and q["support_passes"]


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
        assert a["outcome"]=="POSITIVE" and a["panel"]["dual_queries"]==160
        assert a["panel"]["detected"]==a["panel"]["detected_unique"]==120
        assert a["panel"]["table"]["SINGLE_BROAD"]["SEPARATED"]==40
    except BaseException as error:
        base.write(out+"/original_owned_failure.json",dict(error_type=type(error).__name__,
            error=str(error),source_payload_reads=0))
        raise
    base.write(out+"/qualification.json",dict(status="PASS",source_payload_reads=0,protected_payload_reads=0,
        complete=receipt,checks=["separate reconstructors of source-marked spans and alternative site pairs",
            "true separated and touching matches, complete broad-span aliases, incomplete and signed decisions",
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
