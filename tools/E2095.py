"""Compare grouped spelling memories with identical positional information."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, product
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
from src.statistics.development_models import position_bin
from tools import E2089 as grouped, E2090 as allocation

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2095"
REG = "data/metadata/E2095_registration.json"
PROTOCOL = "experiments/E2095_POSITIONAL_SURFACE_SPELLING_PROTOCOL.md"
CODE = "tools/E2095.py"
HARD_SECONDS = 240
MODELS = ("STATIONARY1", "STATIONARY2", "POSITION1", "POSITION2", "CAL_CLOCK")
CONTRASTS = ((3, 2), (2, 1), (2, 0), (3, 1), (3, 4), (1, 0))
PANELS = {"full": (1000, 20), "novel": (150, 15), "novelty": (500, 20), "repeats": (500, 20)}


def position_tables(sequences, pieces, audit):
    n = len(pieces)
    start, stationary = grouped.transitions(sequences, pieces, audit)
    two = np.zeros((4, n + 1, n, n + 1), dtype=np.int64)
    for seq in sequences:
        sizes = [len(pieces[j]) for j in seq]
        total = sum(sizes)
        tape = (n, *seq, n)
        events = zip(tape, tape[1:], tape[2:])
        if audit:
            for used, (a, b, c) in zip(accumulate(sizes), events, strict=True):
                bucket = 0 if used == total else 1 + position_bin(used, total)[1]
                assert bucket == min(total - used, 3)
                two[bucket, a, b, c] += 1
        else:
            rem = total
            for step, (a, b, c) in enumerate(events):
                rem -= sizes[step]
                two[min(rem, 3), a, b, c] += 1
            assert rem == 0
    one = two.sum(axis=1)
    d1 = one.sum(axis=2, keepdims=True) + 20
    d2 = two.sum(axis=3, keepdims=True) + 20
    pooled = stationary[0, 0]
    if audit:
        first = one / d1 + pooled[None, :, :] * (20 / d1)
        second = two / d2 + first[:, None, :, :] * (20 / d2)
    else:
        first = (one + 20 * pooled[None, :, :]) / d1
        second = (two + 20 * first[:, None, :, :]) / d2
    one_full = np.broadcast_to(first[:, None, :, :], second.shape)
    tables = np.stack((one_full, second))
    assert tables.min() > 0 and np.max(np.abs(tables.sum(axis=-1) - 1.)) < 1e-12
    counts = [int(z.sum()) for z in two]
    assert counts[0] == len(sequences) and sum(counts) == sum(map(len, sequences))
    return start, tables, dict(bucket_counts=counts, transition_count_sha256=sha256(encode(two.tolist())).hexdigest())


def width_mass(start, transitions, pieces, cap, audit):
    n = len(start)
    lens = np.array(list(map(len, pieces)))
    indices = {w: np.flatnonzero(lens == w) for w in sorted(set(lens))}
    output = np.zeros(cap + 1)
    if audit:
        for width in range(1, cap + 1):
            prefix = np.zeros((width + 1, n + 1, n))
            for w, j in indices.items():
                if w <= width:
                    prefix[w, n, j] += start[j]
            for used in range(1, width):
                table = transitions[min(width - used, 3)]
                for w, j in indices.items():
                    if used + w <= width:
                        prefix[used + w, :n][:, j] += np.einsum("ab,abj->bj", prefix[used], table[:, :, j])
            output[width] = np.sum(prefix[width] * transitions[0, :, :, n])
    else:
        suffix = np.zeros((cap + 1, n + 1, n))
        suffix[0] = transitions[0, :, :, n]
        for remain in range(1, cap + 1):
            table = transitions[min(remain, 3)]
            for w, j in indices.items():
                if w <= remain:
                    suffix[remain] += np.einsum("abj,bj->ab", table[:, :, j], suffix[remain - w, :n, j].T)
                    output[remain] += fsum(start[k] * suffix[remain - w, n, k] for k in j)
    assert output[1:].min() > 0. and output[1:].max() <= 1. + 1e-12
    return output


def surface(word, start, tables, pieces, starts, audit):
    n = len(start)
    end = len(word)
    matches = [tuple((j, used + len(pieces[j])) for j in starts[c] if word.startswith(pieces[j], used))
               for used, c in enumerate(word)]
    if audit:
        @lru_cache(maxsize=None)
        def complete(offset, a, b):
            need = end - offset
            if not need:
                return tables[:, 0, a, b, n]
            bucket = 1 + position_bin(offset, end)[1]
            terms = [(tables[:, bucket, a, b, j], complete(dest, b, j)) for j, dest in matches[offset]]
            return [fsum(p[k] * q[k] for p, q in terms) for k in range(2)]

        terms = [(start[j], complete(dest, n, j)) for j, dest in matches[0]]
        values = [fsum(p * q[k] for p, q in terms) for k in range(2)]
    else:
        stages = [defaultdict(lambda: np.zeros(2)) for _ in range(end + 1)]
        for j, dest in matches[0]:
            stages[dest][n, j] += start[j]
        for at in range(1, end):
            bucket = min(end - at, 3)
            for (a, b), weight in stages[at].items():
                for j, dest in matches[at]:
                    stages[dest][b, j] += weight * tables[:, bucket, a, b, j]
        values = [fsum(v[k] * tables[k, 0, a, b, n] for (a, b), v in stages[end].items()) for k in range(2)]
    assert min(values) > 0.
    return values


def fitted_laws(build, cap, audit, budget):
    (stationary, stock, baseline_novel, convention), _ = grouped.fitted_laws(build, cap, audit, budget)
    ids, pieces, _ = grouped.fragment_inventory(build, grouped.ALPHABET)
    index = {unit: j for j, unit in enumerate(ids)}
    pair_digest = sha256(encode(list(zip(ids, pieces, strict=True)))).hexdigest()
    assert pair_digest == convention["inventory_hash"]
    prefixes = {c: [j for j, s in enumerate(pieces) if s.startswith(c)] for c in grouped.ALPHABET}
    positions, widths, proof = {}, {}, {}
    for role in convention["widths"]:
        chosen = [tuple(index[k] for k in row["units"]) for row in build if row["role"] == role]
        start, tables, proof[role] = position_tables(chosen, pieces, audit)
        positions[role] = start, tables
        widths[role] = [width_mass(start, t, pieces, cap, audit).tolist() for t in tables]
        budget()

    @lru_cache(maxsize=20000)
    def raw(word, role):
        _, _, group1, group2, cal = stationary(word, role)
        n = len(word)
        width = log2(convention["widths"][role][2][n])
        raw_position = surface(word, *positions[role], pieces, prefixes, audit)
        position = [width + log2(p / z[n]) for p, z in zip(raw_position, widths[role], strict=True)]
        assert max(group1, group2, *position, cal) <= width + 1e-9
        return group1, group2, *position, cal

    word_widths = defaultdict(list)
    for w in sorted(stock):
        word_widths[len(w)].append(w)
    cells, common_unseen = {}, {}
    for role, arrays in convention["widths"].items():
        common_width = arrays[2]
        fractions = [(0.,) * len(MODELS)]
        for n in range(1, cap + 1):
            p = [raw(w, role) for w in word_widths[n]]
            mass = [fsum(2**r[k] for r in p)/common_width[n] for k in range(len(MODELS))]
            fractions.append(allocation.category_fractions(mass, len(grouped.ALPHABET)**n, len(p)))
        target = 1. - fsum(w * row[-1] for w, row in zip(common_width, fractions, strict=True))
        assert abs(target - baseline_novel[role][4]) < 1e-10 and 0. < target < 1.
        common_unseen[role] = [target] * len(MODELS)
        cells[role] = fractions
        budget()

    @lru_cache(maxsize=20000)
    def matched(word, role):
        seen = cells[role][len(word)]
        selected = seen if word in stock else tuple(1. - x for x in seen)
        assert min(selected) > 0.
        base_bits = raw(word, role)
        out = tuple(bits + (log2(selected[-1]) - log2(p)) for bits, p in zip(base_bits, selected, strict=True))
        assert out[-1] == base_bits[-1]
        return out

    evidence = dict(stationary=convention, position_width_mass=widths, position_count_proof=proof,
                    familiarity_fractions=cells, common_unseen={r: p[0] for r, p in common_unseen.items()})
    return matched, stock, common_unseen, evidence


def summarize(book, panel, seed, audit):
    data = {
        g: [r for r in rows if (panel != "novel" or r[1]) and (panel != "repeats" or r[4] is not None)]
        for g, rows in book.items()
    }
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    required_slots, required_groups = PANELS[panel]
    ok = slots >= required_slots and groups >= required_groups
    if panel in ("full", "novel"):
        metrics = [(MODELS[i] + "_OVER_" + MODELS[j], lambda r, i=i, j=j: r[2][i] - r[2][j])
                   for i, j in CONTRASTS]
        margin = reference.MARGIN
    elif panel == "novelty":
        metrics = [(name, lambda r, i=i: r[1] - r[3][i]) for i, name in enumerate(MODELS)]
        margin = Fraction(5, 100)
    else:
        metrics = [(name, lambda r, i=i: r[4] - r[5][i]) for i, name in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    tests = {}
    for i, (name, delta) in enumerate(metrics):
        tests[name] = dict(status="UNASSESSABLE")
        if ok:
            rates = {}
            for g, rows in data.items():
                mean = Fraction(str(fsum(map(delta, rows)))) / len(rows)
                rates[g] = [mean - reference.EPS, mean + reference.EPS]
            tests[name] = spelling.estimate(rates, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    panels = [v["panels"]["full"]["tests"] for v in views.values()]
    main = [p["POSITION2_OVER_POSITION1"]["status"] for p in panels]
    lower = [p["POSITION1_OVER_STATIONARY2"]["status"] for p in panels]
    if main == ["POSITIVE"] * 2:
        return "POSITION_MATCHED_CONTEXT_ADVANTAGE"
    if main == ["EQUIVALENT"] * 2 and all(v in ("POSITIVE", "EQUIVALENT") for v in lower):
        return "POSITIONAL_FIRST_ORDER_SUFFICIENT"
    return "UNASSESSABLE" if "UNASSESSABLE" in main else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    original = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = original[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        cohort = {r["group"] for r in rows}
        fits, receipts = {}, {}
        for f in sorted({r["fold"] for r in rows}):
            build = [r for r in rows if r["fold"] != f]
            seen = {r["group"] for r in build}
            held = {g for g in cohort if folds[g] == f}
            assert seen and held and not seen & held and seen | held == cohort
            fits[f] = fitted_laws(build, cap, audit, budget)
            receipts[str(f)] = dict(train=sorted(seen), held=sorted(held), train_slots=len(build), fit=fits[f][-1])
            checkpoint(dict(stage="FIT_COMPLETE", view=v, fold=f, train_slots=len(build)))
        book = spelling.score(rows, fits, budget)
        seed = 2095000 + 1000 * vi
        views[v] = dict(fits=receipts, ledger=book, slots=len(rows), max_width=cap,
                        panels={k: summarize(book, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    grouped.qualify()
    pieces = ("a", "b", "ab")
    prefix = {"a": [0, 2], "b": [1]}
    start = np.array([.45, .35, .20])
    rows = [(0, 2, 1), (2, 1), (1, 2, 2, 0), (0, 1, 0), (0, 2, 2), (1,), (2,), (0, 2, 0)]
    first, model, check = position_tables(rows, pieces, False)
    a, b, c = position_tables(rows, pieces, True)
    assert check == c and abs(first - a).max() < 1e-12 and abs(model - b).max() < 1e-12

    designed = np.ones((2, 4, 4, 3, 4))
    for bucket, prev2, prev in product(range(4), range(4), range(3)):
        chosen = 1 if bucket == 1 else 0
        designed[:, bucket, prev2, prev, chosen] += 7
        if prev2 != 3:
            designed[1, bucket, prev2, prev, (prev2 + 1) % 3] += 36
    designed /= designed.sum(axis=-1, keepdims=True)
    neutral = np.broadcast_to(designed[0, 3], designed[0].shape)
    models = np.concatenate((designed, neutral[None]), axis=0)

    def explicit(n):
        out = defaultdict(lambda: np.zeros(3))

        def path(text, a, b, weight):
            left = n - len(text)
            if not left:
                out[text] += weight * models[:, 0, a, b, 3]
            else:
                row = models[:, min(left, 3), a, b, :3]
                for j, piece in enumerate(pieces):
                    if len(piece) <= left:
                        path(text + piece, b, j, weight * row[:, j])

        for j, p in enumerate(pieces):
            if len(p) <= n:
                path(p, 3, j, np.array([start[j]] * 3))
        return out

    for audit in (False, True):
        mass = np.stack([width_mass(start, t, pieces, 6, audit) for t in models])
        gains = []
        for n in range(1, 7):
            rows = explicit(n)
            assert np.max(np.abs(sum(rows.values()) - mass[:, n])) < 1e-13
            for word, value in rows.items():
                actual = surface(word, start, designed, pieces, prefix, audit)
                assert np.max(np.abs(actual - value[:2])) < 1e-13
            gains.append([fsum(p[i]*log2(p[i]/p[j]) for p in (v/mass[:, n] for v in rows.values()))
                          for i, j in ((1, 0), (0, 2))])
        assert min(np.mean(gains[2:], axis=0)) > .02
        no = summarize({}, "full", 2095000, audit)
        assert verdict({"a": dict(panels=dict(full=no)), "b": dict(panels=dict(full=no))}) == "UNASSESSABLE"


def verify_producer_receipt(out, freeze, expected_path):
    spelling.verify_producer_receipt(out, freeze, expected_path)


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
        assert all(p["support"]["passes"] for v in result["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact positional all-path width and surface enumeration",
                     "position-only and longer-context planted probabilities", "two independently counted positional rows",
                     "both full-size mapped launch paths and joint familiarity mass"]))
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
