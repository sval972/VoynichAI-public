"""Compare four page-sharing laws with identical causal shape probabilities."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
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
from tools import E2096 as memory

grouped, allocation = memory.grouped, memory.allocation
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
spelling, reference = grouped.spelling, grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2097"
REG = "data/metadata/E2097_registration.json"
PROTOCOL = "experiments/E2097_MATCHED_EDGE_PREFERENCES_PROTOCOL.md"
CODE = "tools/E2097.py"
HARD_SECONDS = 240
MODELS = ("SHAPE", "WORD", "BEGIN", "END")
CONTRASTS = ((1, 0), (2, 0), (2, 1), (3, 0), (3, 1), (2, 3))
MARGINS = {"ECHO1": F(5, 1000), "ECHO3": F(5, 1000), "REPLACEMENT": F(5, 1000),
           "SHAPE": F(2, 100), "UNFAMILIAR": F(5, 100)}
PANELS = ("ALL", "NOVEL", *MARGINS)
FLAGS = tuple(product((False, True), repeat=2))


def shape(word, stock):
    return len(word), *memory.flags(word), word in stock


def raw_shapes(start, law, parts, cap, audit):
    """Sum all atom paths with classified first and final typed signs."""
    n = len(start)
    widths = np.array(list(map(len, parts)))
    pieces = [(int(k), np.flatnonzero(widths == k)) for k in sorted(set(widths))]
    begins = np.array([p.startswith("q") for p in parts])
    ends = np.array([p.endswith("y") for p in parts])
    values = {}
    for q, y in FLAGS:
        totals = np.zeros(cap + 1)
        if audit:
            tail = np.zeros((cap + 1, n + 1, n))
            tail[0] = law[:, :, n] * (ends == y)
            for need in range(1, cap + 1):
                for size, pick in pieces:
                    if size <= need:
                        tail[need] += np.einsum("abj,bj->ab", law[:, :, pick], tail[need - size, :n, pick].T)
                        first = pick[begins[pick] == q]
                        totals[need] += fsum(start[j] * tail[need - size, n, j] for j in first)
        else:
            prefix = np.zeros((cap + 1, n + 1, n))
            for size, pick in pieces:
                if size <= cap:
                    first = pick[begins[pick] == q]
                    prefix[size, n, first] = start[first]
            for used in range(1, cap + 1):
                totals[used] = np.sum(prefix[used] * law[:, :, n] * (ends == y))
                for size, pick in pieces:
                    if used + size <= cap:
                        prefix[used + size, :n][:, pick] += np.einsum("ab,abj->bj", prefix[used], law[:, :, pick])
        values[q, y] = totals
    return values


def shape_masses(raw, width, original_width, fractions, known, counts, alphabet):
    expected = {}
    for n in range(1, len(width)):
        old, target = fractions[n][1], fractions[n][-1]
        assert abs(fsum(raw[k][n] for k in FLAGS) - original_width[n]) <= original_width[n] * 1e-10
        for q, y in FLAGS:
            cell = (n, q, y)
            final_known = known.get(cell, 0.)
            original = float(width[n] * raw[q, y][n] / original_width[n])
            raw_known = final_known * (old / target) if target else 0.
            gap = original - raw_known
            assert gap >= -1e-9 * width[n], (cell, original, raw_known)
            if n == 1:
                possible = sum(memory.flags(c) == (q, y) for c in alphabet)
            else:
                possible = (1 if q else len(alphabet) - 1) * (1 if y else len(alphabet) - 1) * len(alphabet)**(n - 2)
            unseen = possible - counts.get(cell, 0)
            assert unseen >= 0
            final_unknown = gap * (1. - target) / (1. - old) if unseen else 0.
            assert (final_unknown > 0. if unseen else abs(gap) <= width[n] * 1e-9), (cell, gap, unseen)
            expected[*cell, True] = final_known
            expected[*cell, False] = final_unknown
        for in_stock, target_mass in ((True, target), (False, 1. - target)):
            total = fsum(expected[n, q, y, in_stock] for q, y in FLAGS)
            assert abs(total - width[n] * target_mass) <= 1e-9 * width[n]
    return expected


def fitted(build, cap, audit, budget):
    q, novelty, _, meta = memory.fitted(build, cap, audit, budget)
    stock = {r["word"] for r in build}
    by_shape = defaultdict(list)
    for w in sorted(stock):
        by_shape[shape(w, stock)[:3]].append(w)
    keys, parts, _ = grouped.fragment_inventory(build, grouped.ALPHABET)
    m = meta["grouped_fit"]
    assert sha256(encode(list(zip(keys, parts, strict=True)))).hexdigest() == m["inventory_hash"]
    index = {a: i for i, a in enumerate(keys)}
    by_role = {}
    for role, w in m["widths"].items():
        symbols = [tuple(index[u] for u in r["units"]) for r in build if r["role"] == role]
        start, tables = grouped.transitions(symbols, parts, audit)
        raw = raw_shapes(start, tables[1], parts, cap, audit)
        known = {k: fsum(q(word, role) for word in values) for k, values in by_shape.items()}
        by_role[role] = shape_masses(raw, w[2], m["atomic_widths"][role][1], meta["known_fraction"][role],
                                     known, {k: len(v) for k, v in by_shape.items()}, grouped.ALPHABET)
        beyond_table = 1. - fsum(w[2])
        assert beyond_table >= -1e-10
        recorded_unknown = fsum(x for k, x in by_role[role].items() if not k[-1])
        assert abs(recorded_unknown + beyond_table - novelty[role]) < 1e-9
        budget()
    shape_proof = {role: [[*k, val] for k, val in sorted(data.items())] for role, data in by_role.items()}
    return q, novelty, by_role, meta, shape_proof


def categories(word, stock):
    form = shape(word, stock)
    return form, word, (form, word[1:]), (form, word[:-1])


def family_law(q, shape_by_role, stock, audit, alphabet=grouped.ALPHABET):
    known_edges = defaultdict(list)
    if not audit:
        for w in sorted(stock):
            cats = categories(w, stock)
            for m in (2, 3):
                known_edges[m, cats[m]].append(w)

    @lru_cache(maxsize=20000)
    def family(role, model, category):
        if model == 0:
            return shape_by_role[role][category]
        if model == 1:
            return q(category, role)
        form, stem = category
        if form[-1] and not audit:
            options = known_edges[model, category]
        else:
            surfaces = (c + stem for c in alphabet) if model == 2 else (stem + c for c in alphabet)
            options = [w for w in surfaces if shape(w, stock) == form]
        return fsum(q(w, role) for w in options)
    return family


def mixture(base_mass, h, t, repeat, audit):
    assert t >= 0 and 0 <= h < 1 and -1e-12 <= repeat <= t + 1e-12
    if audit:
        return ((1. - h) * base_mass + h * repeat) / (1. - h + h * t)
    weight = h / (1. - h + h * t)
    return (1. - weight * t) * base_mass + weight * repeat


def anchor_kernel(event, anchor, role, cats, q, family, h):
    base_mass = fsum(q(w, role) for w in event)
    p = []
    for model, cell in enumerate(anchor):
        support = fsum(q(w, role) for w in event if cats(w)[model] == cell)
        reinforced = support / family(role, model, cell) if support else 0.
        assert 0. <= reinforced <= 1. + 1e-9
        p.append((1. - h) * base_mass + h * reinforced)
    return tuple(p)

def evaluate_group(rows, fit, stock, variants, family, cats, h, audit, budget):
    q, novelty, shape_by_role, _, _ = fit
    histories = defaultdict(list)
    history_counts = defaultdict(lambda: [Counter() for _ in MODELS])
    novel_count = Counter()
    scores, unseen_scores, events = [], [], defaultdict(list)
    proof = sha256()
    for i, row in enumerate(rows):
        if i % 128 == 0:
            budget()
        word, role, p = (row[k] for k in ("word", "role", "page"))
        k = p, role
        past = histories[k]
        t = len(past)
        own = cats(word)
        n_novel = sum(not old[0][-1] for old in past) if audit else novel_count[k]
        unknown = word not in stock
        base_prob = q(word, role)
        prob = []
        for m, cell in enumerate(own):
            count = sum(old[m] == cell for old in past) if audit else history_counts[k][m][cell]
            weight = count * base_prob / family(role, m, cell) if count and h else 0.
            res = mixture(base_prob, h, t, weight, audit)
            assert 0. < res <= 1. + 1e-10
            prob.append(log2(res))
        scores.append(prob)
        if unknown:
            unseen_scores.append(prob)
        events["UNFAMILIAR"].append((int(unknown), (mixture(novelty[role], h, t, n_novel, audit),) * len(MODELS)))
        eligible = ["UNFAMILIAR"]
        if t:
            last = past[-1]
            form = last[0]
            count = sum(old[0] == form for old in past) if audit else history_counts[k][0][form]
            shape_prob = mixture(shape_by_role[role][form], h, t, count, audit)
            events["SHAPE"].append((int(own[0] == form), (shape_prob,) * len(MODELS)))
            eligible.append("SHAPE")
            if last[1] in stock:
                options = variants(last[1])
                events["REPLACEMENT"].append((int(word in options), anchor_kernel(options, last, role, cats, q, family, h)))
                eligible.append("REPLACEMENT")
        if t >= 3:
            for name, lag in (("ECHO1", 1), ("ECHO3", 3)):
                anchor = past[-lag]
                events[name].append((int(word == anchor[1]), anchor_kernel((anchor[1],), anchor, role, cats, q, family, h)))
                eligible.append(name)
        proof.update(encode([row["locus"], row["i"], role, t, sha256(encode(word)).hexdigest(), unknown, eligible]))
        past.append(own)
        if not audit:
            for m, cell in enumerate(own):
                history_counts[k][m][cell] += 1
            novel_count[k] += unknown

    def sums(values):
        return [fsum(row[m] for row in values) for m in range(len(MODELS))]
    return dict(all=dict(n=len(scores), sums=sums(scores)), novel=dict(n=len(unseen_scores), sums=sums(unseen_scores)),
                events={name: dict(n=len(values), observed=sum(v[0] for v in values),
                                   expected=sums([v[1] for v in values])) for name, values in events.items()},
                identity_sha256=proof.hexdigest())


def assess(book, name, seed, audit):
    if name in ("ALL", "NOVEL"):
        data = {g: row[name.lower()] for g, row in book.items() if row[name.lower()]["n"]}
        n, k = (1000, 20) if name == "ALL" else (150, 15)
        support = dict(slots=sum(r["n"] for r in data.values()), groups=len(data))
        support["passes"] = support["slots"] >= n and support["groups"] >= k
        tests = {}
        for i, (a, b) in enumerate(CONTRASTS):
            label = MODELS[a] + "_OVER_" + MODELS[b]
            tests[label] = dict(status="UNASSESSABLE")
            if support["passes"]:
                score = {g: (row["sums"][a] - row["sums"][b]) / row["n"] for g, row in data.items()}
                tests[label] = memory.infer(score, seed + i, audit, reference.MARGIN)
        return dict(support=support, tests=tests)
    data = {g: row["events"][name] for g, row in book.items() if name in row["events"]}
    count = sum(r["n"] for r in data.values())
    events = sum(r["observed"] for r in data.values())
    event_groups = sum(r["observed"] > 0 for r in data.values())
    supported = count >= 500 and len(data) >= 20
    if name == "REPLACEMENT":
        supported = supported and events >= 20 and event_groups >= 8
    support = dict(slots=count, groups=len(data), events=events, event_groups=event_groups, passes=supported)
    result = dict(support=support, observed=None, expected=None, tests={})
    for i, m in enumerate(MODELS):
        result["tests"][m] = dict(status="UNASSESSABLE")
        if supported:
            rates = {g: (r["observed"] - r["expected"][i]) / r["n"] for g, r in data.items()}
            result["tests"][m] = memory.infer(rates, seed + i, audit, MARGINS[name])
    if data:
        result["observed"] = fsum(r["observed"] / r["n"] for r in data.values()) / len(data)
        result["expected"] = [fsum(r["expected"][i] / r["n"] for r in data.values()) / len(data) for i in range(len(MODELS))]
    return result


def verdict(views):
    if any(not obj["calibrated"] for obj in views.values()):
        return "UNASSESSABLE_CALIBRATION"
    rows = [v["panels"]["ALL"]["tests"] for v in views.values()]

    def both(label, status):
        return all(r[label]["status"] == status for r in rows)
    begin = all(both("BEGIN_OVER_" + ref, "POSITIVE") for ref in ("WORD", "SHAPE"))
    end = all(both("END_OVER_" + ref, "POSITIVE") for ref in ("WORD", "SHAPE"))
    if begin and both("BEGIN_OVER_END", "POSITIVE"):
        return "BEGIN_SCORE_ADVANTAGE"
    if end and both("BEGIN_OVER_END", "NEGATIVE"):
        return "END_SCORE_ADVANTAGE"
    if begin and end:
        return "EDGE_FAMILIES_GAIN_ORIENTATION_OPEN"
    return "UNASSESSABLE" if any(v["status"] == "UNASSESSABLE" for row in rows for v in row.values()) else "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    original = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = original[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        fold_ids = sorted({r["fold"] for r in rows})
        assert len(fold_ids) == 5
        all_groups = {r["group"] for r in rows}
        ledger, receipts = {}, {}
        grouped_rows = defaultdict(list)
        for r in rows:
            grouped_rows[r["group"]].append(r)
        for i, held in enumerate(fold_ids):
            calibration_fold = fold_ids[(i + 1) % len(fold_ids)]
            build = [r for r in rows if r["fold"] not in (held, calibration_fold)]
            calibrate = [r for r in rows if r["fold"] == calibration_fold]
            g_fit = {r["group"] for r in build}
            g_cal = {r["group"] for r in calibrate}
            g_hold = {g for g in all_groups if folds[g] == held}
            assert all(g_fit and g_cal and g_hold and not x & y for x, y in
                       ((g_fit, g_cal), (g_fit, g_hold), (g_cal, g_hold)))
            assert g_fit | g_cal | g_hold == all_groups
            fit = fitted(build, cap, audit, budget)
            q, _, shape_by_role, meta, shape_proof = fit
            stock = {r["word"] for r in build}
            rate = memory.calibration([dict(r, word=shape(r["word"], stock)) for r in calibrate],
                                      lambda key, role: shape_by_role[role][key], audit, budget)
            variants = memory.neighbors(stock, audit)
            family = family_law(q, shape_by_role, stock, audit)
            cats = lru_cache(maxsize=20000)(lambda word: categories(word, stock))
            receipts[str(held)] = dict(train=sorted(g_fit), calibration=sorted(g_cal), held=sorted(g_hold),
                                     calibration_fold=calibration_fold, train_slots=len(build), calibration_slots=len(calibrate),
                                     rate=rate, vocabulary_sha256=sha256(encode(sorted(stock))).hexdigest(), q_meta=meta,
                                     shape_mass=shape_proof)
            checkpoint(dict(stage="FIT_SEALED", view=v, fold=held, calibration_fold=calibration_fold, h=rate["h"]))
            if not rate["passed"]:
                continue
            for g in sorted(g_hold):
                ledger[g] = evaluate_group(grouped_rows[g], fit, stock, variants, family, cats, rate["h"], audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, slots=ledger[g]["all"]["n"]))
        seed = 2097000 + 1000 * vi
        views[v] = dict(panels={k: assess(ledger, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)},
                        ledger=ledger, fits=receipts, attempted_slots=len(rows),
                        max_width=cap, calibrated=all(row["rate"]["passed"] for row in receipts.values()))
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)

def qualify():
    grouped.qualify()
    alphabet = "aqy"
    cap = 3
    parts = tuple(alphabet) + ("aq", "yy")
    index = {a: i for i, a in enumerate(parts)}
    rows = [tuple(index[a] for a in path) for path in (("a", "aq"), ("q", "yy"), ("yy", "a"), ("aq", "y"))]
    start, tables = grouped.transitions(rows, parts, False)
    law = tables[1]
    n_atom = len(parts)
    surface = defaultdict(float)
    for length in range(1, cap + 1):
        for indices in product(range(n_atom), repeat=length):
            w = "".join(parts[j] for j in indices)
            if len(w) > cap:
                continue
            tape = (n_atom, *indices, n_atom)
            surface[w] += start[indices[0]] * np.prod([law[a, b, c] for a, b, c in zip(tape, tape[1:], tape[2:])])
    stock = {"a", "aa", "aq", "ya", "qq", "qy", "yaq"}
    widths = [0.] + [fsum(p for w, p in surface.items() if len(w) == n) for n in range(1, cap + 1)]
    target = {1: .3, 2: .6, 3: .5}
    fractions = [(0., 0., 0.)] + [(0., fsum(surface[w] for w in stock if len(w) == n) / widths[n], target[n])
                                    for n in range(1, cap + 1)]
    common = [0., .47, .31, .22]
    known, counts, actual = Counter(), Counter(), Counter()
    probs = {}
    for w, mass in surface.items():
        key = shape(w, stock)
        n = key[0]
        old, new = fractions[n][1:]
        factor = new / old if w in stock else (1. - new) / (1. - old)
        probs[w] = mass * common[n] / widths[n] * factor
        actual[key] += probs[w]
        if w in stock:
            known[key[:3]] += probs[w]
            counts[key[:3]] += 1
    for audit in (True, False):
        raw = raw_shapes(start, law, parts, cap, audit)
        for q, y in FLAGS:
            for n in range(1, cap + 1):
                oracle = fsum(p for w, p in surface.items() if len(w) == n and memory.flags(w) == (q, y))
                assert abs(raw[q, y][n] - oracle) < 1e-14
        forms = shape_masses(raw, common, widths, fractions, known, counts, alphabet)
        assert all(abs(p - actual[key]) < 1e-14 for key, p in forms.items())
        family = family_law(lambda w, _: probs[w], {"r": forms}, stock, audit, alphabet)
        cats = {w: categories(w, stock) for w in probs}
        h = .17
        for past in ((), ("aa",), ("aa", "ya", "qy", "aq", "qa", "qa")):
            marginal = defaultdict(Counter)
            for w, p in probs.items():
                observed = [sum(cats[old][m] == cat for old in past) for m, cat in enumerate(cats[w])]
                for m, cat in enumerate(cats[w]):
                    mass = family("r", m, cat)
                    exact = fsum(probs[old] for old in probs if cats[old][m] == cat)
                    assert abs(mass - exact) < 1e-14
                    pred = mixture(p, h, len(past), observed[m] * p / mass, audit)
                    marginal[m][cats[w][0]] += pred
            assert all(abs(fsum(dist.values()) - 1.) < 1e-14 for dist in marginal.values())
            assert all(abs(marginal[m][k] - p) < 1e-14 for m in marginal for k, p in marginal[0].items())
        event = anchor_kernel(("ya",), cats["aa"], "r", cats.__getitem__,
                              lambda w, _: probs[w], family, h)
        assert event[0] > event[1] and event[2] > event[0] and event[1] == event[3]
        # Same orientation information vanishes on singleton spelling families.
        assert abs(family("r", 2, cats["a"][2]) - family("r", 3, cats["a"][3])) < 1e-14
    assert verdict({"x": {"calibrated": False}}) == "UNASSESSABLE_CALIBRATION"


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
        assert all(v["panels"]["ALL"]["support"]["passes"] and v["panels"]["NOVEL"]["support"]["passes"]
                   for v in result["views"].values())
        assert all(z["rate"]["h"] > 0. for v in result["views"].values() for z in v["fits"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exhaustive variable-atom path and typed shape budgets",
                     "exact common causal shape rates and contrasting finite substitutions",
                     "both full-volume disjoint-fit paths and finite known and unseen families"]))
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
