"""Test sign-pair cut evidence among fragment-preserving alternatives."""
from collections import defaultdict, Counter
from functools import lru_cache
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
from tools import E2119 as cuts

fixed, grouped, memory = cuts.fixed, cuts.grouped, cuts.memory
base, page, encode, markers = fixed.base, fixed.page, fixed.encode, fixed.markers
SOURCE, VIEWS, HARD_SECONDS = fixed.SOURCE, fixed.VIEWS, fixed.HARD_SECONDS
MARGIN = fixed.MARGIN
OUT = "results/E2121"
REG = "data/metadata/E2121_registration.json"
PROTOCOL = "experiments/E2121_FRAGMENT_PRESERVING_CUT_PROTOCOL.md"
CODE = "tools/E2121.py"
EXTRA = {"BOTH_UNFRACTURED": (150, 15), "ASYMMETRIC_COST": (150, 15)}
PANELS = cuts.PANELS | EXTRA
MODELS, CONTRASTS = cuts.MODELS, cuts.CONTRASTS


def assemble(words, fragments):
    """Return prefix minimum fragment counts on a typed tape."""
    best = [0] + [len(words) + 1] * len(words)
    for start, sign in enumerate(words):
        for piece in fragments[sign]:
            end = start + len(piece)
            if words.startswith(piece, start):
                best[end] = min(best[end], best[start] + 1)
    return best


def split_costs(tape, a, b, forward, reverse, audit):
    if audit:
        def covered(span):
            @lru_cache(maxsize=None)
            def count(at):
                if at == len(span):
                    return 0
                return min(1 + count(at + len(piece)) for piece in forward[span[at]]
                           if span.startswith(piece, at))
            return count(0)

        total = covered(tape)
        first = covered(tape[:a]) + covered(tape[a:])
        second = covered(tape[:b]) + covered(tape[b:])
    else:
        prefix = assemble(tape, forward)
        suffix = assemble(tape[::-1], reverse)
        total = prefix[-1]
        assert total == suffix[-1]
        first = prefix[a] + suffix[len(tape) - a]
        second = prefix[b] + suffix[len(tape) - b]
    assert 0 < total <= min(first, second) <= max(first, second) <= len(tape)
    return first - total, second - total


def buckets(fragments):
    by_first = defaultdict(list)
    for part in sorted(fragments):
        by_first[part[0]].append(part)
    return by_first


def fit(rows, audit, budget):
    model, stock, evidence = cuts.fit(rows, audit, budget)
    alphabet = fixed.typed.ALPHABET
    fitted = [r for r in rows if r["role"] == "INTERIOR"]
    _, fragments, _ = grouped.fragment_inventory(fitted, alphabet)
    fragments = set(fragments) | set(alphabet)
    assert all(not set(part) - set(alphabet) for part in fragments)
    forward = buckets(fragments)
    reverse = buckets(p[::-1] for p in fragments)

    def inspect_pair(word, at, other):
        tape = "".join(alphabet[i] for i in word)
        ca, cb = split_costs(tape, at, other, forward, reverse, audit)
        return ca, cb

    evidence.update(fragment_count=len(fragments), multi_sign=sum(len(f) > 1 for f in fragments),
                    fragment_sha256=sha256(encode(sorted(fragments))).hexdigest())
    budget()
    return (model, inspect_pair), stock, evidence


def group_record(rows, fitted, stock, budget):
    model, inspect_pair = fitted
    indices = Counter()
    records = defaultdict(list)
    cost_wins = 0

    def record(word, at, other):
        nonlocal cost_wins
        scores, hits = model(word, at, other)
        ca, cb = inspect_pair(word, at, other)
        indices[f"{ca},{cb}"] += 1
        if ca == cb == 0:
            records["BOTH_UNFRACTURED"].append((scores, hits))
        if ca != cb:
            records["ASYMMETRIC_COST"].append((scores, hits))
            cost_wins += int(ca < cb)
        return scores, hits

    result = cuts.group_record(rows, record, stock, budget)
    assert sum(indices.values()) == result["counts"]["eligible"]
    for name in EXTRA:
        points = records[name]
        n = len(points)
        sums = [fsum(scores[k] for scores, _ in points) for k in range(len(MODELS))]
        hits = [fsum(correct[k] for _, correct in points) for k in range(len(MODELS))]
        result["panels"][name] = dict(n=n, scores=[*sums, -float(n)], hits=hits)
    assert indices["0,0"] == result["panels"]["BOTH_UNFRACTURED"]["n"]
    assert cost_wins <= result["panels"]["ASYMMETRIC_COST"]["n"]
    result.update(fragment_cost_counts=dict(indices), lower_cost_wins=cost_wins)
    return result


def assess(book, panel, seed, audit):
    if panel in cuts.PANELS:
        return cuts.assess(book, panel, seed, audit)
    cells = {g: row["panels"][panel] for g, row in book.items() if row["panels"][panel]["n"]}
    groups, n = len(cells), sum(r["n"] for r in cells.values())
    nmin, gmin = EXTRA[panel]
    passed = n >= nmin and groups >= gmin
    tests = {}
    for index, (key, (plus, minus)) in enumerate(CONTRASTS.items()):
        values = {g: (r["scores"][plus] - r["scores"][minus]) / r["n"] for g, r in cells.items()}
        tests[key] = memory.infer(values, seed+index, audit, MARGIN) if passed else dict(status="UNASSESSABLE")
    accuracy = [fsum(r["hits"][k] / r["n"] for r in cells.values()) / groups
                for k in range(len(MODELS))] if groups else []
    out = dict(support=dict(slots=n, groups=groups, passes=passed), tests=tests, accuracy=accuracy)
    if panel == "ASYMMETRIC_COST":
        correct = [book[g]["lower_cost_wins"] / r["n"] for g, r in cells.items()]
        out.update(lower_cost_accuracy=fsum(correct) / groups if groups else None)
    return out


def verdict(views):
    tests = [v["panels"]["BOTH_UNFRACTURED"]["tests"] for v in views.values()]
    primary = tuple(t["FULL_OVER_EDGES"]["status"] for t in tests)
    full = tuple(t["FULL_OVER_FAIR"]["status"] for t in tests)
    edges = tuple(t["EDGES_OVER_FAIR"]["status"] for t in tests)
    positive = ("POSITIVE",) * 2
    if "UNASSESSABLE" in primary:
        return "UNASSESSABLE"
    if primary == positive and full == positive:
        return "PAIR_GAIN_AT_FRAGMENT_PRESERVING_CUTS"
    if primary == ("EQUIVALENT",) * 2 and edges == positive:
        return "EDGE_SUFFICIENCY_AT_FRAGMENT_PRESERVING_CUTS"
    if primary == ("NEGATIVE",) * 2 and edges == positive:
        return "EDGE_LAW_FAVORED_AT_FRAGMENT_PRESERVING_CUTS"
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
        views[v]=dict(panels={p:assess(book,p,2121000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)},
                      ledger=book,fits=fits,full_words=len(rows))
    return dict(outcome=verdict(views),views=views,source_policy_counts=policy,protected_access=False)

def qualify():
    cuts.qualify()
    fragments = {"a", "b", "c", "ab", "bc", "cc"}
    f = buckets(fragments)
    r = buckets(p[::-1] for p in fragments)
    for audit in (False, True):
        assert split_costs("aabcaa", 2, 4, f, r, audit) == (0, 0)
        assert split_costs("abac", 1, 2, f, r, audit) == (1, 0)
        assert split_costs("abac", 2, 1, f, r, audit) == (0, 1)
        assert split_costs("abcab", 1, 2, f, r, audit) == (0, 0)
        assert split_costs("abcaca", 2, 4, f, r, audit) == (0, 0)
        assert split_costs("abab", 1, 3, f, r, audit) == (1, 1)
        assert split_costs("aaaa", 1, 3, f, r, audit) == (0, 0)
    from itertools import product
    for size in range(4, 8):
        for word in product("abc", repeat=size):
            tape = "".join(word)
            observed, alternate = 2, size - 2
            assert split_costs(tape, observed, alternate, f, r, False) == split_costs(
                tape, observed, alternate, f, r, True)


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
        assert all(all(v["panels"][p]["support"]["passes"] for p in ("FULL","DISJOINT","BOTH_UNFRACTURED"))
                   for v in result["views"].values())
        assert all(v["panels"]["ASYMMETRIC_COST"]["support"]["slots"] > 0 for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["same signed tape and unordered width pair across both candidates",
                     "independent minimum-fragment cover with same tape and cut symmetry",
                     "exact E2119 baseline and whole-run fragment support conservation"]))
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
