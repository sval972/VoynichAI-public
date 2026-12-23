"""Compare word splices with exactly matched directed pair counts."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2142 as previous

grouped, memory = previous.grouped, previous.memory
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
OUT = "results/E2146"
REG = "data/metadata/E2146_registration.json"
PROTOCOL = "experiments/E2146_EXACT_ADJACENCY_SPLICE_PROTOCOL.md"
CODE = "tools/E2146.py"
CAP = 48
MODELS = (*grouped.MODELS, "FAIR")
PANELS = {"MATCHED_STOCK": (120,18), "ALL": (120,18), "ALL_UNFAMILIAR": (80,15),
          "SAME_SINGLE_GROUP": (80,15)}
CONTRASTS = {
    "TYPED2_OVER_FAIR": (1,5),
    "GROUP1_OVER_FAIR": (2,5),
    "GROUP1_OVER_TYPED2": (2,1),
    "GROUP2_OVER_TYPED2": (3,1),
    "GROUP2_OVER_GROUP1": (3,2),
    "CAL_CLOCK_OVER_FAIR": (4,5),
}


def pivot_positions(a,b):
    assert len(a) == len(b)
    return [k for k in range(1,len(a)-2) if a[k] == b[k] and a[k-1] != b[k-1] and a[k+1] != b[k+1]]


def move(a,b,k):
    return a[:k+1]+b[k+1:],b[:k+1]+a[k+1:]


def paired_marker_shape(a,b):
    return tuple(sorted((w.startswith("q"), w.endswith("y")) for w in (a,b)))


def compare_invariants(a,b,c,d,k,audit):
    assert a[k] == b[k] == c[k] == d[k]
    assert a != c and a != d and b != c and b != d
    assert a[:2] == c[:2] and b[:2] == d[:2] and a[-2:] == d[-2:] and b[-2:] == c[-2:]
    if audit:
        # Check the complete directed pairs at each ordinal, not just their pooled counts.
        for i in range(1,len(a)):
            assert sorted((a[i-1:i+1],b[i-1:i+1])) == sorted((c[i-1:i+1],d[i-1:i+1]))
        old = Counter(w[i-2:i+1] for w in (a,b) for i in range(2,len(w)))
        new = Counter(w[i-2:i+1] for w in (c,d) for i in range(2,len(w)))
        old.subtract(new)
        target = Counter((a[k-1:k+2],b[k-1:k+2]))
        target.subtract((c[k-1:k+2],d[k-1:k+2]))
        assert old == target and len(+target) == len(-target) == 2
        assert pivot_positions(a,b) == pivot_positions(c,d) and move(c,d,k)==(a,b)


def singleton_group(row,k):
    at=0
    for unit,part in zip(row["units"],row["parts"],strict=True):
        if at >= k:
            return unit if at == k and len(part)==1 else None
        at += len(part)
    return None


def pair_roster(rows,audit,budget):
    width_cells=defaultdict(list)
    counts=Counter(words=0,too_short=0,unpaired=0,pairs=0,no_pivot=0,marker_change=0,eligible=0)
    cases=[]
    for r in rows:
        w=r["word"]
        counts["words"]+=1
        if len(w)<4:
            counts["too_short"]+=1
        else:
            width_cells[r["page"],r["role"],len(w)].append(r)
    for _,members in sorted(width_cells.items()):
        members.sort(key=lambda r:(r["source_line_start"],r["i"],r["locus"]))
        counts["unpaired"]+=len(members)%2
        original=zip(members[::2],members[1::2]) if audit else (
            (members[i],members[i+1]) for i in range(0,len(members)-1,2))
        for a,b in original:
            counts["pairs"]+=1
            x,y=a["word"],b["word"]
            possible=pivot_positions(x,y)
            if not possible:
                counts["no_pivot"]+=1
                continue
            k=min(possible,key=lambda p:(abs(2*p-(len(x)-1)),p))
            new=move(x,y,k)
            compare_invariants(x,y,*new,k,audit)
            if paired_marker_shape(x,y)!=paired_marker_shape(*new):
                counts["marker_change"]+=1
                continue
            px,py=singleton_group(a,k),singleton_group(b,k)
            case=([x,y,*new],a["role"],px is not None and px==py,k,
                  (a["locus"],a["i"],b["locus"],b["i"]))
            cases.append(case)
            counts["eligible"]+=1
        budget()
    assert counts["words"]==counts["too_short"]+counts["unpaired"]+2*counts["pairs"]
    assert counts["pairs"]==sum(counts[k] for k in ("no_pivot","marker_change","eligible"))
    return cases,dict(counts)


def pair_score(bits,audit):
    original=tuple(a+b for a,b in zip(bits[0],bits[1],strict=True))
    alternate=tuple(a+b for a,b in zip(bits[2],bits[3],strict=True))
    scores=[]
    for a,b in zip(original,alternate,strict=True):
        if audit:
            m=max(a,b)
            score=a-m-log2(fsum((2.**(a-m),2.**(b-m))))
        else:
            score=-float(np.logaddexp2(0.,b-a))
        scores.append(score)
    assert len(scores)==len(MODELS)-1 and abs(scores[0]+1.)<1e-10
    assert all(np.isfinite(z) and z <= 1e-9 for z in scores)
    return (-1.,*scores[1:],-1.)


def group_record(cases,forecast,stock,audit,budget):
    sums={p:[0.]*len(MODELS) for p in PANELS}
    counts=Counter()
    proof=sha256()
    for i,(words,role,single,k,locs) in enumerate(cases):
        flags=tuple(w in stock for w in words)
        matched=sum(flags[:2])==sum(flags[2:])
        labels=["ALL"]
        if matched:
            labels.append("MATCHED_STOCK")
            if single:
                labels.append("SAME_SINGLE_GROUP")
        if not any(flags):
            labels.append("ALL_UNFAMILIAR")
        result=pair_score([forecast(w,role) for w in words],audit)
        for name in labels:
            counts[name]+=1
            sums[name]=[a+b for a,b in zip(sums[name],result,strict=True)]
        proof.update(encode([locs,role,k,sha256(encode(words)).hexdigest(),labels,flags]))
        if i%128==0:
            budget()
    return dict(trials_sha256=proof.hexdigest(),panels={p:dict(n=counts[p],scores=sums[p]) for p in PANELS})


def assess(book,name,seed,audit):
    live={g:r["panels"][name] for g,r in book.items() if r["panels"][name]["n"]}
    n=sum(r["n"] for r in live.values())
    a,b=PANELS[name]
    ready=n>=a and len(live)>=b
    tests={}
    for i,(label,(x,y)) in enumerate(CONTRASTS.items()):
        values={g:(r["scores"][x]-r["scores"][y])/r["n"] for g,r in live.items()}
        tests[label]=memory.infer(values,seed+i,audit,.02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n,groups=len(live),passes=ready),tests=tests)


def verdict(views):
    joint=[v["panels"]["MATCHED_STOCK"]["tests"]["TYPED2_OVER_FAIR"]["status"] for v in views.values()]
    if "UNASSESSABLE" in joint:
        return "UNASSESSABLE_MATCHED_SPLICE"
    if all(s=="POSITIVE" for s in joint):
        return "BEYOND_EXACT_DIRECTED_PAIR_COUNTS"
    if all(s=="EQUIVALENT" for s in joint):
        return "TYPED2_EQUIVALENT_TO_PAIR_LAW"
    if all(s=="NEGATIVE" for s in joint):
        return "TYPED2_LOSES_TO_PAIR_LAW"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        census,roster={},{}
        for g,r in sorted(groups.items()):
            cases,info=pair_roster(r,audit,budget)
            census[g]=info
            if cases:
                roster[g]=cases
        ledger,fits={},{}
        checkpoint(dict(stage="CANDIDATE_CENSUS",view=v,groups=len(roster),n=sum(map(len,roster.values()))))
        for fold in range(5):
            held=sorted(g for g in roster if folds[g]==fold)
            if not held:
                continue
            train=[r for r in rows if r["fold"]!=fold]
            build={r["group"] for r in train}
            assert build and not build.intersection(held)
            (forecast,stock,_novel,fit),_inspect=grouped.fitted_laws(train,CAP,audit,budget)
            fits[str(fold)]=dict(train=sorted(build),held=held,train_slots=len(train),model=fit,
                                 stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in held:
                ledger[g]=group_record(roster[g],forecast,stock,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(roster[g])))
        assert set(ledger)==set(roster)
        panels={p:assess(ledger,p,2146000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        views[v]=dict(census=census,ledger=ledger,panels=panels,fits=fits)
    return dict(outcome=verdict(views),models=MODELS,views=views,source_policy_counts=policy,
                protected_access=False)


def qualify():
    x,y="uvbarcpeas","uvdotckoul"
    k,=pivot_positions(x,y)
    assert k==5
    a,b=move(x,y,k)
    assert move(a,b,k)==(x,y) and paired_marker_shape(x,y)==paired_marker_shape(a,b)
    assert paired_marker_shape("qaba","bacy")!=paired_marker_shape("qaby","baca")
    bits=[(-1.,-1.,-1.,-1.,-1.),(-1.,-2.,-3.,-4.,-5.),
          (-1.,-5.,-4.,-3.,-2.),(-1.,-1.,-1.,-1.,-1.)]
    for audit in (False,True):
        compare_invariants(x,y,a,b,k,audit)
        first,last=pair_score(bits,audit),pair_score(bits[2:]+bits[:2],audit)
        assert all(abs(2**p+2**q-1.)<1e-12 for p,q in zip(first,last,strict=True))
        assert first[0]==first[-1]==-1. and first[1]>-1.
        assert assess({},"MATCHED_STOCK",2146000,audit)["support"]["passes"] is False


def owned_records():
    letters,groups="fghijklmnopqrstuvwxyz",{}
    literals=dict(zip("abcdefghijklmnopqrstuvwxyz",("A"+c for c in "123456789abcdefghijklmnopq"),strict=True))
    for row,split,folds in grouped.owned_records():
        words,units,spans=map(list,(row["tokens"],row["units"],row["spans"]))
        physical=row["locus_id"].split(".",1)[0]
        idx=groups.setdefault(physical,len(groups))
        prefix=letters[idx//len(letters)]+letters[idx%len(letters)]
        if len(words)>=6:
            for i,w in enumerate((prefix+"barcpeas",prefix+"dotckoul"),2):
                words[i]=w
                units[i]=[literals[c] for c in w]
                spans[i]=[dict(start=j,end=j+1,code=literals[c],rule_line=1) for j,c in enumerate(w)]
        yield row|dict(tokens=words,units=units,spans=spans),split,folds


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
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
                path=path, sha256=digest, role="OWNED_INVENTED" if owned else "DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 8 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(panel["support"]["passes"] for view in result["views"].values()
                   for panel in view["panels"].values())
        assert result["outcome"] == "BEYOND_EXACT_DIRECTED_PAIR_COUNTS"
        assert all(len(view["fits"]) == 5 for view in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact ordinal directed-pair equality and changed facing triples",
                     "asymmetric neutral membership and two-candidate normalized likelihood",
                     "both complete source-free runs with unfamiliar and singleton-group support"]))
    print(out + "/qualification.json")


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
    split, folds = markers.aligned.edit.coverage.setup.layout_metadata()
    audit = "--audit" in sys.argv
    phase = "auditor" if audit else "producer"
    assert not (ROOT / OUT / f"{phase}_started.json").exists()
    if audit:
        verify_producer_receipt(OUT, freeze, next(iter(SOURCE)))
    result = run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
