"""Compare reversible and directed two-fragment continuations at a matched budget."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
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
from tools import E2132 as parent

grouped, category, direction = parent.grouped, parent.category, parent.direction

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2133"
REG = "data/metadata/E2133_registration.json"
PROTOCOL = "experiments/E2133_REVERSIBLE_TWO_GROUP_MEMORY_PROTOCOL.md"
CODE = "tools/E2133.py"
HARD_SECONDS = 240
MODELS = ("REV_CYCLE2", "DIR_CYCLE2", "REV_GROUP", "DIR_GROUP2", "TYPED2", "CAL_CLOCK")
PANELS = category.PANELS
CONTRASTS = ((1, 0), (0, 2), (1, 5), (0, 5), (1, 3), (0, 3), (3, 4), (1, 4), (0, 4))


def cyclic_counts(sequences, n, audit):
    counts = np.zeros((n, n, n), dtype=np.int64)
    for seq in sequences:
        if audit:
            for i, a in enumerate(seq):
                b, c = (seq[(i + k) % len(seq)] for k in (1, 2))
                counts[a, b, c] += 1
        else:
            indices = np.asarray(seq, dtype=np.intp)
            np.add.at(counts, (indices, np.roll(indices, -1), np.roll(indices, -2)), 1)
    outgoing, incoming = counts.sum(axis=2), counts.sum(axis=0)
    assert np.array_equal(outgoing, incoming) and counts.sum() == sum(map(len, sequences))
    return counts, outgoing


def stationary_laws(sequences, base, audit):
    n = base.shape[1]
    counts, pairs = cyclic_counts(sequences, n, audit)
    pooled = (pairs + pairs.T)*.5 + 1./n
    marginal = pooled.sum(axis=1)
    prior = pooled[:, :, None] * pooled[None, :, :] / marginal[None, :, None]
    prior /= fsum(map(float, marginal))
    assert abs(prior.sum() - 1.) < 1e-12
    assert np.allclose(prior, prior.transpose(2, 1, 0), rtol=0., atol=1e-12)
    occupied = int(np.count_nonzero(pairs))
    directed = counts + 20*occupied*prior
    reversible = (directed + directed.transpose(2, 1, 0))*.5
    laws, evidence = [], {}
    for label, joint in (("reversible", reversible), ("directed", directed)):
        outgoing = joint.sum(axis=2)
        incoming = joint.sum(axis=0)
        assert np.allclose(outgoing, incoming, rtol=0., atol=1e-9)
        transitions = joint / outgoing[:, :, None]
        reconstructed_flow = outgoing[:, :, None] * transitions
        reverse_gap = float(np.max(np.abs(reconstructed_flow - reconstructed_flow.transpose(2, 1, 0))))
        if label == "reversible":
            assert np.allclose(outgoing, outgoing.T, rtol=0., atol=1e-9)
            assert reverse_gap < 1e-9
        law = base.copy()
        stops = base[:n, :, n]
        law[:n, :, :n] = transitions * (1. - stops[:, :, None])
        assert np.array_equal(law[:, :, n], base[:, :, n]) and np.array_equal(law[n], base[n])
        assert law.min() > 0. and np.max(np.abs(law.sum(axis=2)-1.)) < 1e-12
        laws.append(law)
        evidence[label] = dict(reverse_gap=reverse_gap, balanced=True)
    evidence.update(occupied_pairs=occupied, cyclic_events=int(counts.sum()),
                    boundary_windows=sum(min(2, len(s)) for s in sequences),
                    counts_sha256=sha256(counts.astype("<i8").tobytes()).hexdigest())
    return np.stack(laws), evidence


def fitted_laws(build, cap, audit, budget):
    typed, stock, typed_novel, typed_info = spelling.fitted_laws(build, cap, audit, budget)
    keys, parts, fallback = grouped.fragment_inventory(build, grouped.ALPHABET)
    assert len(keys) <= 96 and all(set(s) <= set(grouped.ALPHABET) for s in parts)
    index = {u: i for i, u in enumerate(keys)}
    prefixes = {c: [i for i, s in enumerate(parts) if s.startswith(c)] for c in grouped.ALPHABET}
    all_widths, params, certificates = {}, {}, {}
    for role in typed_info["widths"]:
        sequences = [tuple(index[u] for u in r["units"]) for r in build if r["role"] == role]
        start, pair = direction.fit_grouped(sequences, parts, audit)
        direct_start, orders = grouped.transitions(sequences, parts, audit)
        assert np.array_equal(start, direct_start) and np.array_equal(pair[1], orders[0])
        cyclic, certificates[role] = stationary_laws(sequences, orders[1], audit)
        baseline = np.stack((pair[0], orders[1]))
        laws = (*cyclic, *baseline)
        all_widths[role] = [grouped.output_width(start, law, parts, cap, audit).tolist() for law in laws]
        params[role] = (start, cyclic, baseline)
        budget()

    @lru_cache(maxsize=20000)
    def raw_bits(word, role):
        start, cyclic, baseline = params[role]
        rev_dir, count = grouped.surface(word, start, cyclic, parts, prefixes, audit)
        previous, check = grouped.surface(word, start, baseline, parts, prefixes, audit)
        assert count == check
        raw = (*rev_dir, *previous)
        n = len(word)
        common = log2(typed_info["widths"][role][2][n])
        group_bits = tuple(common + log2(p / widths[n])
                           for p, widths in zip(raw, all_widths[role], strict=True))
        _, longer, clock = typed(word, role)
        assert max(*group_bits, longer, clock) <= common + 1e-9
        return (*group_bits, longer, clock)

    by_width = defaultdict(list)
    for word in sorted(stock):
        by_width[len(word)].append(word)
    assert max(by_width) <= cap
    known, common_novel = {}, {}
    for role, widths in typed_info["widths"].items():
        total = widths[2]
        cells = known[role] = [(0.,)*len(MODELS)]
        for n in range(1, cap + 1):
            strings = by_width[n]
            rows = [raw_bits(word, role) for word in strings]
            if audit:
                seen = [fsum(2.**r[i] for r in rows) / total[n] for i in range(len(MODELS))]
            else:
                width_log = log2(total[n])
                seen = [fsum(2.**(r[i] - width_log) for r in rows) for i in range(len(MODELS))]
            cells.append(category.category_fractions(seen, len(grouped.ALPHABET)**n, len(strings)))
        new = 1. - fsum(p[-1]*w for p, w in zip(cells, total, strict=True))
        assert 0. < new < 1. and abs(new - typed_novel[role][2]) < 1e-10
        common_novel[role] = new
        budget()

    @lru_cache(maxsize=20000)
    def predict(word, role):
        raw = raw_bits(word, role)
        n = len(word)
        unfamiliar = word not in stock
        width_log = log2(typed_info["widths"][role][2][n])
        scores, move = parent.equalize(raw, known[role][n], unfamiliar, width_log)
        return scores, int(unfamiliar), raw[1] - raw[0], move

    meta = dict(group_widths=all_widths, common_widths={r:w[2] for r,w in typed_info["widths"].items()},
                known_fraction=known, common_novel=common_novel,
                inventory_hash=sha256(encode(list(zip(keys, parts, strict=True)))).hexdigest(),
                stock_hash=sha256(encode(sorted(stock))).hexdigest(), literal_fallback=fallback,
                stationarity=certificates, stock_sizes={str(n):len(by_width[n]) for n in range(1,cap+1)})
    return predict, common_novel, meta


def assess(book, panel, seed, audit):
    def keep(row):
        if panel == "novel":
            return row[1] == 1
        if panel == "familiar":
            return row[1] == 0
        return panel != "repeats" or row[4] is not None

    data = {g: [r for r in rows if keep(r)] for g, rows in book.items()}
    data = {g: rows for g, rows in data.items() if rows}
    slots, groups = sum(map(len, data.values())), len(data)
    s, g = PANELS[panel]
    ok = slots >= s and groups >= g
    if panel == "novelty":
        keys = [("COMMON", lambda row: row[1] - row[3])]
        margin = Fraction(5, 100)
    elif panel == "repeats":
        keys = [(m, lambda row, i=i: row[4] - row[5][i]) for i, m in enumerate(MODELS)]
        margin = Fraction(5, 1000)
    else:
        keys = [(MODELS[i] + "_OVER_" + MODELS[j], lambda row, i=i, j=j: row[2][i] - row[2][j])
                for i, j in CONTRASTS]
        keys += [("RAW_DIR_OVER_REV", lambda row: row[6]),
                 ("ALLOCATION_DIR_OVER_REV", lambda row: row[7])]
        margin = reference.MARGIN
    tests = {}
    for i, (m, metric) in enumerate(keys):
        tests[m] = dict(status="UNASSESSABLE")
        if ok:
            sums = {}
            for g, rows in data.items():
                delta = Fraction(str(fsum(map(metric, rows)))) / len(rows)
                sums[g] = [delta - reference.EPS, delta + reference.EPS]
            tests[m] = spelling.estimate(sums, seed + i, audit, margin)
    return dict(support=dict(slots=slots, groups=groups, passes=ok), tests=tests)


def verdict(views):
    tests = [r["panels"][p]["tests"] for r in views.values() for p in ("full", "novel")]

    def status(name):
        return [t[name]["status"] for t in tests]

    main = status("DIR_CYCLE2_OVER_REV_CYCLE2")
    positive = ["POSITIVE"] * 4
    if "UNASSESSABLE" in main:
        return "UNASSESSABLE"
    if main == positive and status("DIR_CYCLE2_OVER_CAL_CLOCK") == positive:
        return "DIRECTION_REMAINS_WITH_TWO_GROUPS"
    if (status("REV_CYCLE2_OVER_REV_GROUP") == positive and
            status("REV_CYCLE2_OVER_CAL_CLOCK") == positive):
        if main == ["NEGATIVE"] * 4:
            return "REVERSIBLE_MEMORY_FAVORED"
        if main == ["EQUIVALENT"] * 4:
            return "REVERSIBLE_MEMORY_SUFFICIENT"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    by_view = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = by_view[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        cohort = {r["group"] for r in rows}
        fits, receipts = {}, {}
        for f in sorted({r["fold"] for r in rows}):
            build = [r for r in rows if r["fold"] != f]
            fit_groups = {r["group"] for r in build}
            held = {g for g in cohort if folds[g] == f}
            assert fit_groups and held and not fit_groups & held and fit_groups | held == cohort
            fits[f] = fitted_laws(build, cap, audit, budget)
            receipts[str(f)] = dict(train=sorted(fit_groups), held=sorted(held), train_slots=len(build), fit=fits[f][-1])
            checkpoint(dict(stage="FIT_COMPLETE", view=v, fold=f, train_slots=len(build)))
        book = category.score_rows(rows, fits, budget)
        seed = 2133000 + 1000 * vi
        views[v] = dict(fits=receipts, ledger=book, slots=len(rows), max_width=cap,
                        panels={k: assess(book, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)})
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    parent.qualify()
    cases = [(0, 1, 2)] * 90 + [(0,), (1, 1), (2, 2, 0)]
    basis_start, basis = grouped.transitions(cases, "abc", False)
    laws, evidence = stationary_laws(cases, basis[1], False)
    independently, proof = stationary_laws(cases, basis[1], True)
    assert np.array_equal(laws, independently) and evidence == proof
    assert evidence["reversible"]["reverse_gap"] < 1e-12
    assert evidence["directed"]["reverse_gap"] > 80
    assert evidence["boundary_windows"] == 185 and evidence["cyclic_events"] == 276
    from itertools import product
    for i, law in enumerate(laws):
        continuation = law[:3, :, :3] / (1. - law[:3, :, 3, None])
        kernel = np.zeros((9, 9))
        for a, b, c in product(range(3), repeat=3):
            kernel[3*a+b, 3*b+c] = continuation[a, b, c]
        pair_mass = (np.full(9, 1./9) @ np.linalg.matrix_power(kernel, 1000)).reshape((3, 3))
        assert np.max(np.abs(pair_mass.ravel() @ kernel - pair_mass.ravel())) < 1e-12
        difference = []
        for a, b, c, d in product(range(3), repeat=4):
            fwd = pair_mass[a, b] * continuation[a, b, c] * continuation[b, c, d]
            rev = pair_mass[d, c] * continuation[d, c, b] * continuation[c, b, a]
            difference.append(abs(fwd - rev))
        assert max(difference) > .01 if i else max(difference) < 1e-12
    symmetric = cases + [tuple(reversed(w)) for w in cases]
    _, base_symmetric = grouped.transitions(symmetric, "abc", False)
    sym, cert = stationary_laws(symmetric, base_symmetric[1], True)
    assert np.array_equal(sym[0], sym[1]) and cert["directed"]["reverse_gap"] < 1e-12

    for audit in (False, True):
        starts = {c: [i] for i, c in enumerate("abc")}
        masses = [grouped.output_width(basis_start, t, "abc", 5, audit) for t in laws]
        for width in range(1, 6):
            surfaces = ["".join(w) for w in product("abc", repeat=width)]
            rows = [grouped.surface(w, basis_start, laws, "abc", starts, audit)[0] for w in surfaces]
            for i in range(2):
                assert abs(fsum(row[i] for row in rows) - masses[i][width]) < 1e-12
        for k in ("full", "novel"):
            no = assess({}, k, 2133000, audit)
            assert no["tests"]["DIR_CYCLE2_OVER_REV_CYCLE2"]["status"] == "UNASSESSABLE"
    toy = [
        ("POSITIVE", "POSITIVE", "OPEN", "OPEN", "DIRECTION_REMAINS_WITH_TWO_GROUPS"),
        ("NEGATIVE", "OPEN", "POSITIVE", "POSITIVE", "REVERSIBLE_MEMORY_FAVORED"),
        ("EQUIVALENT", "OPEN", "POSITIVE", "POSITIVE", "REVERSIBLE_MEMORY_SUFFICIENT"),
        ("POSITIVE", "OPEN", "OPEN", "OPEN", "OPEN_OR_MIXED"),
        ("UNASSESSABLE", "OPEN", "OPEN", "OPEN", "UNASSESSABLE"),
    ]
    names = ("DIR_CYCLE2_OVER_REV_CYCLE2", "DIR_CYCLE2_OVER_CAL_CLOCK",
             "REV_CYCLE2_OVER_REV_GROUP", "REV_CYCLE2_OVER_CAL_CLOCK")
    for *statuses, answer in toy:
        assays = {m: dict(status=s) for m, s in zip(names, statuses, strict=True)}
        assert verdict({v: dict(panels={p: dict(tests=assays) for p in ("full", "novel")}
                                 ) for v in VIEWS}) == answer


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
        assert len(encode(result)) < 12 * 1024**2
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
                 complete=receipt, checks=["balanced stationary pair flows and path reversal",
                     "directed and symmetric plant cases; original start and stop factors",
                     "exact finite surface-to-width sums and frozen decision branches",
                     "both complete invented routes on common width and familiarity cells"]))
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
