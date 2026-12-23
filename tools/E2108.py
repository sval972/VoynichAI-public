"""Separate continuation from emitted-sign choice at exact two-sign ends."""
from collections import defaultdict
from hashlib import sha256
from math import fsum, prod
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(),1600))
from tools import E2088 as crossing, E2105 as fixed

grouped, memory = fixed.grouped, fixed.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
PARTS, PANELS, MARGIN, LIMITS = fixed.PARTS, fixed.PANELS, fixed.MARGIN, fixed.LIMITS
OUT = "results/E2108"
REG = "data/metadata/E2108_registration.json"
PROTOCOL = "experiments/E2108_FIXED_ENDS_CONTINUATION_CHOICE_PROTOCOL.md"
CODE = "tools/E2108.py"
MODELS = ("BASE", "SURVIVAL", "CHOICE", "BOTH")
CONTRASTS = {"ADD_CHOICE":(3,1), "ADD_CONTINUATION":(3,2), "CHOICE_ALONE":(2,0),
             "CONTINUATION_ALONE":(1,0), "BOTH_OVER_BASE":(3,0)}


def crossed(laws, audit):
    models = crossing.law_crosses(laws[0], laws[1], audit)
    assert len(models) == 4
    return laws, np.stack((models[1], models[2]))


def fit(rows, audit, budget):
    stock = {r["word"] for r in rows}
    bins = fixed.known_cells(stock)
    alphabet, index = fixed.typed.ALPHABET, fixed.typed.INDEX
    roles = defaultdict(list)
    for row in rows:
        roles[row["role"]].append(tuple(index[c] for c in row["word"]))
    original, hybrid = {}, {}
    for role, words in sorted(roles.items()):
        _, laws = grouped.transitions(words, alphabet, audit)
        one, two = crossed(laws, audit)
        original[role] = fixed.fit_role(one, bins, stock, index, audit)
        hybrid[role] = fixed.fit_role(two, bins, stock, index, audit)
        budget()
    evidence = dict(stock_size=len(stock), end_class_count=len(bins),
                    role_counts={r: len(w) for r, w in roles.items()})
    return (original, hybrid), stock, evidence


def group_record(rows, models, stock, budget):
    natural, hybrids = (fixed.group_record(rows, law, stock, budget) for law in models)
    for k in ("all_words", "identity_sha256", "counts"):
        assert natural[k] == hybrids[k]
    for panel in PANELS:
        x, y = natural["panels"][panel], hybrids["panels"][panel]
        assert x["n"] == y["n"]
        for key in PARTS:
            short, long = x["sums"][key]
            survival, choice = y["sums"][key]
            x["sums"][key] = [short, survival, choice, long]
    return natural


def assess(book, panel, seed, audit):
    cells = {g: r["panels"][panel] for g, r in book.items() if r["panels"][panel]["n"]}
    slots = sum(r["n"] for r in cells.values())
    min_words, min_groups = LIMITS[panel]
    ok = slots >= min_words and len(cells) >= min_groups
    tests = {}
    for j, key in enumerate(PARTS):
        tests[key] = {}
        for k, (label, (plus, minus)) in enumerate(CONTRASTS.items()):
            weights = {g: (r["sums"][key][plus] - r["sums"][key][minus])/r["n"] for g, r in cells.items()}
            tests[key][label] = memory.infer(weights, seed + 10*j + k, audit, MARGIN) if ok else dict(
                status="UNASSESSABLE")
    return dict(support=dict(slots=slots, groups=len(cells), passes=ok), tests=tests)


def verdict(views):
    full = [v["panels"]["FULL"]["tests"]["full"] for v in views.values()]
    if any(z["ADD_CHOICE"]["status"] == "UNASSESSABLE" for z in full):
        return "UNASSESSABLE"
    choice = tuple(z["ADD_CHOICE"]["status"] for z in full)
    continue_ = tuple(z["ADD_CONTINUATION"]["status"] for z in full)
    pos, equiv = ("POSITIVE",)*2, ("EQUIVALENT",)*2
    outcomes = {(pos, pos):"BOTH_CONTRIBUTE", (pos, equiv):"CHOICE_ONLY_SUPPORTED",
                (equiv, pos):"CONTINUATION_ONLY_SUPPORTED", (equiv, equiv):"PRACTICAL_PARITY"}
    return outcomes.get((choice, continue_), "OPEN_OR_MIXED")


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
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=book[g]["counts"]["informative"]))
        assert set(book)==set(groups)
        views[v]=dict(panels={p:assess(book,p,2108000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)
def qualify():
    fixed.qualify()
    from itertools import product
    short = np.tile([0.2, 0.4, 0.4], (3, 2, 1))
    long = np.array([[[0.2,0.6,0.2],[0.4,0.1,0.5]],
                     [[0.6,0.3,0.1],[0.1,0.3,0.6]],
                     [[0.25,0.35,0.4],[0.55,0.15,0.3]]])
    original = np.stack((short, long))
    index = {"a":0, "b":1}
    words = ["ab"+"".join(w)+"ab" for w in product(index, repeat=3)]
    stock = {words[1], words[2], words[3]}
    assert len(stock & set(words)) == 3 and words[0] not in stock
    for audit in (False, True):
        direct, alt = crossed(original, audit)
        assert np.array_equal(direct, original)
        assert np.array_equal(alt[0,...,-1], long[...,-1])
        assert np.array_equal(alt[1,...,-1], short[...,-1])
        assert np.max(np.abs(alt[0,...,:-1]/(1-long[...,-1:]) - short[...,:-1]/0.6)) < 1e-14
        assert np.max(np.abs(alt[1,...,:-1]/0.6 - long[...,:-1]/(1-long[...,-1:]))) < 1e-14
        tables = (direct[0], alt[0], alt[1], direct[1])
        scorers = [fixed.fit_role(pair, fixed.known_cells(stock), stock, index, audit) for pair in (direct,alt)]
        for word in words:
            match = [w for w in words if (w in stock)==(word in stock)]
            first = [w for w in match if w[2]==word[2]]
            if word in stock:
                assert len(match) >= 1
            values = [scorer(word) for scorer in scorers]
            for k, (pair_id, i) in enumerate(((0,0),(1,0),(1,1),(0,1))):
                def mass(w):
                    s = [index[x] for x in w]
                    return prod(tables[k][a,b,c] for a,b,c in zip(s,s[1:],s[2:]))
                full, middle, remainder, (n,m) = values[pair_id]
                assert (n,m)==(len(match),len(first))
                denom, partial = fsum(map(mass,match)), fsum(map(mass,first))
                assert max(abs(2.**reported - expected) for reported,expected in [
                    (full[i],mass(word)/denom),(middle[i],partial/denom),(remainder[i],mass(word)/partial)]) < 1e-13
        assert assess({}, "FULL", 2108000, audit)["tests"]["full"]["ADD_CHOICE"]["status"] == "UNASSESSABLE"
    # Neutral and non-neutral contrasts over an identical informative roster.
    sums = {"full":[-100.,-80.,-100.,-80.], "first":[-10.]*4, "rest":[-90.,-70.,-90.,-70.]}
    ledger = {str(j):{"panels":{"FULL":dict(n=20,sums=sums)}} for j in range(20)}
    hit = assess(ledger, "FULL", 2108000, True)
    assert hit["tests"]["full"]["ADD_CHOICE"]["status"] == "EQUIVALENT"
    assert hit["tests"]["full"]["ADD_CONTINUATION"]["status"] == "POSITIVE"
    views = {v:{"panels":{"FULL":hit}} for v in VIEWS}
    assert verdict(views) == "CONTINUATION_ONLY_SUPPORTED"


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","UNFAMILIAR","REMAINDER"))
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact original endpoints and independent finite-stock partitions",
                     "explicit fixed hazard and choice rows checked independently",
                     "direct enumeration, directional verdict, full-volume group folds"]))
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
