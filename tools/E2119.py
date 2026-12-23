"""Attribute first-order cut evidence to one-sign edges and paired continuation."""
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
from tools import E2116 as parent

fixed, grouped, memory = parent.fixed, parent.grouped, parent.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2119"
REG = "data/metadata/E2119_registration.json"
PROTOCOL = "experiments/E2119_CUT_EDGE_PAIR_FACTORS_PROTOCOL.md"
CODE = "tools/E2119.py"
PANELS = {"FULL": (300, 20), "SAME_LEFT": (150, 15), "SAME_RIGHT": (150, 15),
          "STOCK_MATCHED": (150, 15), "DISJOINT": (150, 15)}
MODELS = ("STOP", "ONSET", "PAIR", "EDGES", "FULL")
CONTRASTS = {
    "FULL_OVER_EDGES": (4, 3), "FULL_OVER_FAIR": (4, 5), "EDGES_OVER_FAIR": (3, 5),
    "STOP_OVER_FAIR": (0, 5), "ONSET_OVER_FAIR": (1, 5), "PAIR_OVER_FAIR": (2, 5),
    "EDGES_OVER_STOP": (3, 0), "EDGES_OVER_ONSET": (3, 1), "FULL_OVER_PAIR": (4, 2),
}


def factors(start, first_order, pooled):
    stop = first_order[:, -1]
    continuing = 1. - stop
    choice = first_order[:, :-1] / continuing[:, None]
    assert np.allclose(choice.sum(axis=1), 1., atol=1e-12, rtol=0.)
    return (np.log2(stop / continuing), np.log2(start / pooled),
            np.log2(pooled[None, :] / choice))


def components(word, at, other, tables):
    left, right = word[at - 1:at + 1]
    other_left, other_right = word[other - 1:other + 1]
    stop, onset, pair = tables
    s = stop[left] - stop[other_left]
    u = onset[right] - onset[other_right]
    p = pair[left, right] - pair[other_left, other_right]
    return np.array((s, u, p, s + u, s + u + p))


def fit(rows, audit, budget):
    alphabet, index = fixed.typed.ALPHABET, fixed.typed.INDEX
    stock = {r["word"] for r in rows}
    inner = [tuple(index[c] for c in r["word"]) for r in rows if r["role"] == "INTERIOR"]
    assert inner
    start, laws = grouped.transitions(inner, alphabet, audit)
    size = len(start)
    one = laws[0, 0]
    if audit:
        counts = np.zeros(size, dtype=int)
        for word in inner:
            for sign in word[1:]:
                counts[sign] += 1
    else:
        counts = np.bincount([sign for word in inner for sign in word[1:]], minlength=size)
    pooled = (counts + 1. / size) / (counts.sum() + 1.)
    assert abs(pooled.sum() - 1.) < 1e-12
    tables = factors(start, one, pooled)
    head = np.log2(start)
    logged_laws = np.log2(np.repeat(laws[:1], 4, axis=0))

    def score(word, at, other):
        assert 2 <= min(at, other) < max(at, other) <= len(word) - 2
        odds = components(word, at, other, tables)
        if audit:
            direct = parent.direct_odds(word, at, other, head, logged_laws)[0]
            seam = lambda cut: (head[word[cut]] + np.log2(one[word[cut - 1], -1])
                               - np.log2(one[word[cut - 1], word[cut]]))
            assert abs(direct - (seam(at) - seam(other))) < 1e-10
            assert abs(direct - odds[-1]) < 1e-10
            odds[-1] = direct
        logs = -np.logaddexp2(0., -odds)
        hits = np.where(odds > 1e-10, 1., np.where(odds < -1e-10, 0., .5))
        assert np.max(logs) < 1e-10 and np.all(np.isfinite(logs))
        return tuple(logs), tuple(hits)

    budget()
    return score, stock, dict(stock_size=len(stock), interior_fit_words=len(inner),
                              pooled_counts=counts.tolist())


def group_record(rows,model,stock,budget):
    by_line=defaultdict(list)
    for row in rows:
        by_line[row["locus"]].append(row)
    counts=dict(edges=0,role=0,short=0,equal_width=0,eligible=0,stock_matched=0,disjoint=0,same_left=0,same_right=0)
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
            same_left = tape[actual - 1] == tape[alternate - 1]
            same_right = tape[actual] == tape[alternate]
            counts["same_left"] += int(same_left)
            counts["same_right"] += int(same_right)
            row=(scores,hits)
            if same_left:
                assert scores[0] == -1. and hits[0] == .5
                records["SAME_LEFT"].append(row)
            if same_right:
                assert scores[1] == -1. and hits[1] == .5
                records["SAME_RIGHT"].append(row)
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
    tests = [v["panels"]["FULL"]["tests"] for v in views.values()]
    increment = tuple(t["FULL_OVER_EDGES"]["status"] for t in tests)
    full = tuple(t["FULL_OVER_FAIR"]["status"] for t in tests)
    edges = tuple(t["EDGES_OVER_FAIR"]["status"] for t in tests)
    positive = ("POSITIVE",) * 2
    if "UNASSESSABLE" in increment:
        return "UNASSESSABLE"
    if increment == positive and full == positive:
        return "WITHIN_WORD_PAIR_INCREMENT"
    if increment == ("NEGATIVE",) * 2 and edges == positive:
        return "SINGLE_EDGE_LAW_FAVORED"
    if increment == ("EQUIVALENT",) * 2 and edges == positive:
        return "SINGLE_EDGE_SUFFICIENCY"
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
        views[v]=dict(panels={p:assess(book,p,2119000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)

def qualify():
    head = np.array([.50, .25, .25])
    pooled = np.array([.25, .50, .25])
    stop = np.array([.20, .35, .50])
    independent = np.repeat(pooled[None, :], 3, axis=0)
    dependent = independent.copy()
    dependent[0] = [.05, .85, .10]
    dependent[1] = [.65, .10, .25]
    independent_choice = np.column_stack(((1. - stop[:, None]) * independent, stop))
    pair_choice = np.column_stack(((1. - stop[:, None]) * dependent, stop))
    plain = factors(head, independent_choice, pooled)
    corrected = factors(head, pair_choice, pooled)
    assert np.max(np.abs(plain[-1])) < 1e-12
    a, b = 2, 5
    for word in ((0, 1, 2, 0, 1, 0, 2), (1, 0, 1, 0, 0, 2, 1), (1, 0, 2, 0, 1, 2, 1)):
        for one, law in ((independent_choice, plain), (pair_choice, corrected)):
            logs = np.log2(np.broadcast_to(one, (4, 4, 3, 4)))
            odds = components(word, a, b, law)
            assert np.max(np.abs(odds + components(word, b, a, law))) < 1e-12
            assert abs(parent.direct_odds(word, a, b, np.log2(head), logs)[0] - odds[-1]) < 1e-12
            assert np.max(np.abs(np.exp2(-np.logaddexp2(0.,-odds)) +
                                 np.exp2(-np.logaddexp2(0., odds)) - 1.)) < 1e-12
            if word[a - 1] == word[b - 1]:
                assert odds[0] == 0.
            if word[a] == word[b]:
                assert odds[1] == 0.
    live = components((0, 1, 2, 0, 1, 0, 2), a, b, corrected)
    assert abs(live[2]) > .1 and live[0] == 0.
    assert assess({}, "FULL", 2119000, False)["tests"]["FULL_OVER_EDGES"]["status"] == "UNASSESSABLE"
    for status, expected in (("POSITIVE", "WITHIN_WORD_PAIR_INCREMENT"),
                             ("NEGATIVE", "SINGLE_EDGE_LAW_FAVORED"),
                             ("EQUIVALENT", "SINGLE_EDGE_SUFFICIENCY"),
                             ("OPEN", "OPEN_OR_MIXED"), ("UNASSESSABLE", "UNASSESSABLE")):
        tests = {k: dict(status="POSITIVE") for k in CONTRASTS}
        tests["FULL_OVER_EDGES"]["status"] = status
        paired = {v: dict(panels={"FULL": dict(tests=tests)}) for v in VIEWS}
        assert verdict(paired) == expected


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
                     "independent full products and exact three-factor cancellation",
                     "independent and paired continuation controls, same-side cancellation and complete invented folds"]))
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
