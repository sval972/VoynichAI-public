"""Recover ordinary spaces from a fixed tape and two possible width orders."""
from collections import defaultdict
from hashlib import sha256
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E2108 as factor, E2109 as inventory

fixed, grouped, memory = inventory.fixed, inventory.grouped, inventory.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2116"
REG = "data/metadata/E2116_registration.json"
PROTOCOL = "experiments/E2116_WIDTH_ORDER_CUT_PROTOCOL.md"
CODE = "tools/E2116.py"
PANELS = {"FULL":(300,20),"STOCK_MATCHED":(150,15),"DISJOINT":(150,15)}
MODELS = ("ONE","STOP2","CHOICE2","TWO")
CONTRASTS = {"TWO_OVER_ONE":(3,0),"ONE_OVER_FAIR":(0,4),"TWO_OVER_FAIR":(3,4),
             "ADD_CHOICE":(3,1),"ADD_STOP":(3,2),"CHOICE_ALONE":(2,0),"STOP_ALONE":(1,0)}


def direct_odds(word,observed,alternative,start,laws):
    sentinel=len(start)

    def complete(span):
        marked=(sentinel,*span,sentinel)
        terms=[laws[:,a,b,c] for a,b,c in zip(marked,marked[1:],marked[2:])]
        return start[span[0]]+np.array([fsum(t[k] for t in terms) for k in range(4)])

    def split(at):
        return complete(word[:at])+complete(word[at:])
    return split(observed)-split(alternative)


def local_odds(word,observed,alternative,start,laws):
    """Cancel the unchanged interior, first start and final stop."""
    sentinel=len(start)

    def edge(at):
        a,b,c,d=word[at-2:at+2]
        return (laws[:,a,b,sentinel]+start[c]+laws[:,sentinel,c,d]-
                laws[:,a,b,c]-laws[:,b,c,d])

    return edge(observed)-edge(alternative)


def fit(rows,audit,budget):
    alphabet,index=fixed.typed.ALPHABET,fixed.typed.INDEX
    stock={r["word"] for r in rows}
    inner=[tuple(index[c] for c in r["word"]) for r in rows if r["role"]=="INTERIOR"]
    assert inner
    start,laws=grouped.transitions(inner,alphabet,audit)
    shapes=factor.crossing.law_crosses(laws[0],laws[1],audit)
    stacked=np.stack((laws[0],shapes[1],shapes[2],laws[1]))
    assert np.max(np.abs(stacked.sum(axis=3)-1.))<1e-12
    logged_start,logged_laws=np.log2(start),np.log2(stacked)

    def score(word,at,other):
        assert 2<=min(at,other)<max(at,other)<=len(word)-2
        odds=local_odds if audit else direct_odds
        value=odds(word,at,other,logged_start,logged_laws)
        logs=-np.logaddexp2(0.,-value)
        hits=np.where(value>1e-10,1.,np.where(value < -1e-10,0.,.5))
        assert np.max(logs)<1e-10 and np.all(np.isfinite(logs))
        return tuple(logs),tuple(hits)

    budget()
    return score,stock,dict(stock_size=len(stock),interior_fit_words=len(inner))


def group_record(rows,model,stock,budget):
    by_line=defaultdict(list)
    for row in rows:
        by_line[row["locus"]].append(row)
    counts=dict(edges=0,role=0,short=0,equal_width=0,eligible=0,stock_matched=0,disjoint=0)
    records=defaultdict(list)
    fingerprint=sha256()
    index=fixed.typed.INDEX
    for line,values in sorted(by_line.items()):
        ordered=sorted(values,key=lambda r:r["i"])
        assert [r["i"] for r in ordered]==list(range(1,len(ordered)+1))
        budget()
        for a,b in zip(ordered,ordered[1:]):
            counts["edges"]+=1
            assert all(a[k]==b[k] for k in ("group","page","fold"))
            if (a["role"],b["role"])!=("INTERIOR","INTERIOR"):
                counts["role"]+=1
                continue
            left,right=a["word"],b["word"]
            actual,alternate=len(left),len(right)
            if min(actual,alternate)<2:
                counts["short"]+=1
                continue
            if actual==alternate:
                counts["equal_width"]+=1
                continue
            tape=left+right
            decoy=(tape[:alternate], tape[alternate:])
            assert sorted(map(len,decoy))==sorted((actual,alternate))
            pair=tuple(index[c] for c in tape)
            scores,hits=model(pair,actual,alternate)
            k=sum(w in stock for w in (left,right))
            other=sum(w in stock for w in decoy)
            disjoint=a["i"]%2==0
            counts["eligible"]+=1
            counts["stock_matched"]+=int(k==other)
            counts["disjoint"]+=int(disjoint)
            row=(scores,hits)
            records["FULL"].append(row)
            if k==other:
                records["STOCK_MATCHED"].append(row)
            if disjoint:
                records["DISJOINT"].append(row)
            fingerprint.update(encode([line,a["i"],sha256(encode(tape)).hexdigest(),actual,alternate,k,other,disjoint]))
    assert counts["edges"]==len(rows)-len(by_line)
    assert counts["edges"]==sum(counts[k] for k in ("role","short","equal_width","eligible"))
    panels={}
    for key in PANELS:
        points=records[key]
        n=len(points)
        scores=[fsum(z[0][k] for z in points) for k in range(len(MODELS))]
        hits=[fsum(z[1][k] for z in points) for k in range(len(MODELS))]
        panels[key]=dict(n=n,scores=[*scores,-float(n)],hits=hits)
    return dict(panels=panels,counts=counts,all_words=len(rows),lines=len(by_line),
                identity_sha256=fingerprint.hexdigest())


def assess(book,panel,seed,audit):
    cells={g:r["panels"][panel] for g,r in book.items() if r["panels"][panel]["n"]}
    groups,n=len(cells),sum(r["n"] for r in cells.values())
    nmin,gmin=PANELS[panel]
    ok=n>=nmin and groups>=gmin
    tests={}
    for j,(key,(plus,minus)) in enumerate(CONTRASTS.items()):
        values={g:(r["scores"][plus]-r["scores"][minus])/r["n"] for g,r in cells.items()}
        tests[key]=memory.infer(values,seed+j,audit,MARGIN) if ok else dict(status="UNASSESSABLE")
    accuracy=[fsum(r["hits"][k]/r["n"] for r in cells.values())/groups for k in range(len(MODELS))] if groups else []
    return dict(support=dict(slots=n,groups=groups,passes=ok),tests=tests,accuracy=accuracy)


def verdict(views):
    tests=[v["panels"]["FULL"]["tests"] for v in views.values()]
    increment=tuple(t["TWO_OVER_ONE"]["status"] for t in tests)
    one=tuple(t["ONE_OVER_FAIR"]["status"] for t in tests)
    two=tuple(t["TWO_OVER_FAIR"]["status"] for t in tests)
    positive=("POSITIVE",)*2
    if "UNASSESSABLE" in increment:
        return "UNASSESSABLE"
    if increment==positive and two==positive:
        return "TWO_SIGN_CUT_GAIN"
    if increment==("NEGATIVE",)*2 and one==positive:
        return "ONE_SIGN_CUT_GAIN"
    if increment==("EQUIVALENT",)*2 and one==two==positive:
        return "CUT_GAIN_WITH_DEPTH_PARITY"
    if one==two==positive:
        return "CUT_GAIN_DEPTH_OPEN"
    return "OPEN_OR_MIXED"


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    recorded=grouped.input_rows(raw,entries,audit,budget)
    views={}
    for vi,v in enumerate(VIEWS):
        rows=recorded[v]
        assert len(rows)==(5000,12676)[vi]
        ids=sorted({r["fold"] for r in rows})
        assert len(ids)==5
        groups=defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        book,fits={},{}
        for h in ids:
            build=[r for r in rows if r["fold"]!=h]
            train={r["group"] for r in build}
            held={g for g in groups if folds[g]==h}
            assert train and held and not train&held and train|held==set(groups)
            models,stock,evidence=fit(build,audit,budget)
            fits[str(h)]=dict(train=sorted(train),held=sorted(held),train_slots=len(build),fit=evidence,
                              stock_sha256=sha256(encode(sorted(stock))).hexdigest())
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=h))
            for g in sorted(held):
                assert g not in book
                book[g]=group_record(groups[g],models,stock,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["eligible"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2116000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    alphabet=("a","b","c")
    examples=("aba","abb","abcca","cab","cca","abbca","bab","aaab")*40
    rows=[tuple(alphabet.index(c) for c in w) for w in examples]
    for audit in (False,True):
        start,laws=grouped.transitions(rows,alphabet,audit)
        crossed=factor.crossing.law_crosses(laws[0],laws[1],audit)
        combined=np.stack((laws[0],crossed[1],crossed[2],laws[1]))
        head,table=np.log2(start),np.log2(combined)
        unequal=0.
        for word in ((0,1,2,0,1,2,2),(2,1,0,1,0,1,0,1),(0,0,0,0,0,0,0)):
            a,b=2,len(word)-2
            x=direct_odds(word,a,b,head,table)
            y=local_odds(word,a,b,head,table)
            assert np.max(np.abs(x-y))<1e-12
            assert np.max(np.abs(y+local_odds(word,b,a,head,table)))<1e-12
            p,q=np.exp2(-np.logaddexp2(0.,-y)),np.exp2(-np.logaddexp2(0.,y))
            assert np.max(np.abs(p+q-1))<1e-12
            # A width-only probability changes neither binary odds nor score.
            original=y+np.log2(.19)+np.log2(.08)
            swapped=y+np.log2(.08)+np.log2(.19)
            assert np.max(np.abs(original-swapped))<1e-12
            unequal=max(unequal,float(np.max(np.abs(x[3]-x[0]))))
        assert unequal>.01
        tied=local_odds((0,1,0,1,0,1,0,1),2,4,head,table)
        assert np.max(np.abs(tied))<1e-12
        assert assess({},"FULL",2116000,audit)["tests"]["TWO_OVER_ONE"]["status"]=="UNASSESSABLE"
    paired={v:dict(panels={"FULL":dict(tests={k:dict(status="POSITIVE") for k in CONTRASTS})})
            for v in VIEWS}
    assert verdict(paired)=="TWO_SIGN_CUT_GAIN"


def verify_producer_receipt(out, freeze, expected_path):
    fixed.verify_producer_receipt(out, freeze, expected_path)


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
            for r, split, folds in grouped.owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","DISJOINT"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["same signed tape and unordered width pair across both candidates",
                     "independent full products and local cancellation, odds symmetry, fair control",
                     "full invented physical folds and original same-role adjacency"]))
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
