"""Test a single optional leading or trailing unit in shared spelling."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, product
from math import exp2, fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2025 as prior

bridge, base, page, encode = prior.bridge, prior.base, prior.page, prior.encode
ref, markers, roles = prior.ref, prior.markers, prior.roles
SOURCE, VIEWS, Q, MAPS = prior.SOURCE, prior.VIEWS, prior.Q, prior.MAPS
MODELS = ("ADD_LEADING", "ADD_TRAILING")
EDGES = ("FIRST_ONLY", "LAST_ONLY", "BOTH", "NEITHER")
EVENTS = ("EXACT", "SUBSTITUTION", "INDEL", *EDGES)
BLOCKED = {"ADD_LEADING": ("LAST_ONLY", "NEITHER"), "ADD_TRAILING": ("FIRST_ONLY", "NEITHER")}
OUT = "results/E2026"
REG = "data/metadata/E2026_registration.json"
PROTOCOL = "experiments/E2026_OPTIONAL_EDGE_UNIT_PROTOCOL.md"
CODE = "tools/E2026.py"
HARD_SECONDS = 900


def projections(words, units, arm):
    bins = {}
    flags = []
    pairs = []
    for w in words:
        seq = units[w]
        assert seq
        removed = seq[1:] if arm == "ADD_LEADING" else seq[:-1]
        full = bins.setdefault(seq, len(bins))
        reduced = bins.setdefault(removed, len(bins)) if removed else full
        flags.append((1, 1) if removed else (2, 0))
        pairs.append((full, reduced))
    return np.asarray(pairs, dtype=np.intp), np.asarray(flags, dtype=np.int64), len(bins)


def projected(packed, indexes, numerators, n):
    levels = np.zeros((len(packed), n), dtype=np.int64)
    for row, single in zip(levels, packed, strict=True):
        np.add.at(row, indexes.ravel(), (single[:, None] * numerators).ravel())
    assert np.all(levels > 0) and np.all(np.sum(levels, axis=1) == 2 * Q)
    common = np.min(levels, axis=0)
    return levels, common, int(np.sum(common))


def vector_gain(projection, profiles, shared_cap, target, roles_, audit):
    if shared_cap == 0:
        return 0.0
    indexes, n, _ = projection
    levels, common, pool = profiles
    k = indexes[target]
    pi = n[target] / 2
    positive = pi > 0
    bases, inverse = np.unique(k[positive], return_inverse=True)
    absent = (pool - int(np.sum(common[bases]))) / pool
    mass = np.concatenate(([absent], common[bases] / pool))
    p = levels[roles_[:, None], k]
    amplitude, weights = prior.quadrature((len(target) + 2) // 2 + (2 if audit else 0))
    amplitude = amplitude * shared_cap
    fraction = amplitude / pool
    if audit:
        complement = np.sum(pi * (1 - common[k] / p), axis=1)
        remaining = (1 - fraction)[:, None] + fraction[:, None] * complement[None, :]
        log_remaining = np.log(remaining)
        selected = remaining[:, :, None] + amplitude[:, None, None] * pi / p
        improvements = (np.log(selected) - log_remaining[:, :, None])[:, positive]
        grouped = np.stack([np.bincount(inverse, weights=row, minlength=len(bases)) for row in improvements])
    else:
        center = np.sum(pi * (common[k] / p), axis=1)
        remove = fraction[:, None] * center[None, :]
        log_remaining = np.log1p(-remove)
        add = amplitude[:, None, None] * (pi / p)[None, :, :]
        improvements = (np.log1p(add - remove[:, :, None]) - log_remaining[:, :, None])[:, positive]
        buckets = np.zeros((len(bases), len(amplitude)))
        np.add.at(buckets, inverse, improvements.T)
        grouped = buckets.T
    assert np.all(np.isfinite(grouped)) and np.all(np.isfinite(log_remaining))
    all_gains = np.column_stack([np.zeros(len(amplitude)), grouped])
    active = mass > 0
    medium = np.logaddexp.reduce(all_gains[:, active] + np.log(mass[active]), axis=1)
    whole = np.sum(log_remaining, axis=1) + medium
    return float(np.logaddexp.reduce(whole + np.log(weights)) / np.log(2))


def placement(a, b, audit):
    short, long = sorted((a, b), key=len)
    assert len(long) == len(short) + 1
    if audit:
        allowed = [i for i in range(len(long)) if long[:i] + long[i + 1:] == short]
        assert allowed
        left, right = 0 in allowed, len(long) - 1 in allowed
    else:
        left, right = long[1:] == short, long[:-1] == short
    return {(True, False): 0, (False, True): 1, (True, True): 2, (False, False): 3}[(left, right)]


def classify_graph(graph, units, audit):
    groups = [[] for _ in EDGES]
    for a, b in graph.edges[1]:
        groups[placement(units[a], units[b], audit)].append((a, b))
    split = bridge.graph_from((graph.edges[0], *groups))
    assert sum(map(len, split.edges[1:])) == len(graph.edges[1])
    return split


def observed_cells(target, graph, audit):
    lines = defaultdict(lambda: defaultdict(Counter))
    inventory = defaultdict(Counter)
    for x in target:
        r = x.cell[1]
        lines[x.line][r][x.word] += 1
        if not audit:
            inventory[r][x.word] += 1
    counts = defaultdict(lambda: [0] * 7)
    if audit:
        for first, second in combinations(lines.values(), 2):
            for r, s in product(first, second):
                if r == s:
                    continue
                results = roles.directed_mass(first[r], second[s], graph)
                total = counts[tuple(sorted((r, s)))]
                for j, value in enumerate(results):
                    total[j] += value
    else:
        empty = Counter()
        for r, s in combinations(sorted(inventory), 2):
            results = roles.directed_mass(inventory[r], inventory[s], graph)
            for line in lines.values():
                left, right = line.get(r, empty), line.get(s, empty)
                if left and right:
                    same = roles.directed_mass(left, right, graph)
                    results = [a - b for a, b in zip(results, same, strict=True)]
            if results[0]:
                counts[r, s] = results
    assert all(0 <= sum(c[1:]) <= c[0] and min(c) >= 0 for c in counts.values())
    return {k: v[:3] + [sum(v[3:])] + v[3:] for k, v in sorted(counts.items())}


def insert_indel(v):
    return [*v[:2], sum(v[2:]), *v[2:]]


def capacity_parameters(projection, profile):
    k, n, _ = projection
    levels, common, pool = profile
    distribution = common / pool
    weights = (n / 2) * (pool / levels[:, k])
    centered = np.sum(weights * distribution[k], axis=2)
    return k, weights, centered, distribution


def event_shift(parameters, a, b, packed, edge_lists, audit):
    k, weights, centered, distribution = parameters
    output = []
    for left, right in edge_lists:
        vectors = (packed[a, left] / Q) * (packed[b, right] / Q)
        lp, rp = weights[a, left], weights[b, right]
        overlap = np.zeros(len(left))
        lk, rk = k[left], k[right]
        for i, j in product(range(2), repeat=2):
            cross = lp[:, i] * rp[:, j] * distribution[lk[:, i]]
            same = lk[:, i] == rk[:, j]
            if audit:
                overlap[same] += cross[same]
            else:
                overlap += cross * same
        subtract = centered[a, left] * centered[b, right]
        if audit:
            amount = fsum(map(float, vectors * overlap)) - fsum(map(float, vectors * subtract))
        else:
            amount = float(np.sum(vectors * (overlap - subtract)))
        output.append(amount)
    return insert_indel(output)


def analyze_part(target, donors, fit, configs, graphs, words, word_id, audit, budget):
    observed = {name: observed_cells(target, graph, audit) for name, (graph, _) in graphs.items()}
    pairs = sum(z[0] for z in observed[MAPS[0]].values())
    row = dict(pairs=pairs, familiar=len(target), panels={},
               target_sha=sha256(encode([(x.line, x.index, x.cell[1]) for x in target])).hexdigest())
    if not pairs:
        assert not observed[MAPS[1]]
        return row
    assert {r: x[:2] for r, x in observed[MAPS[0]].items()} == {
            r: x[:2] for r, x in observed[MAPS[1]].items()}
    ordered_roles = sorted({x.cell[1] for x in target})
    role_id = {r: i for i, r in enumerate(ordered_roles)}
    q = ref.local_profiles(donors, fit, ordered_roles, audit)
    packed = {r: bridge.bound.fitpack.integer_law(prob, audit) for r, prob in q.items()}
    array = np.asarray([[packed[r][w] for w in words] for r in ordered_roles], dtype=np.int64)
    assert np.all(array > 0)
    row["marginal_sha"] = sha256(encode([(r, [packed[r][w] for w in words]) for r in ordered_roles])).hexdigest()
    row["iid_log2"] = fsum(log2(packed[x.cell[1]][x.word] / Q) for x in target)
    target_ids = np.array([word_id[x.word] for x in target])
    target_roles = np.array([role_id[x.cell[1]] for x in target])
    for label in MAPS:
        graph, edges = graphs[label]
        config = configs[label]
        projected_laws = {m: projected(array, *config[m]) for m in MODELS}
        capacity = {m: p[2] for m, p in projected_laws.items()}
        cap = min(capacity.values())
        params = {m: capacity_parameters(config[m], projected_laws[m]) for m in MODELS}
        gains = {m: vector_gain(config[m], projected_laws[m], cap, target_ids, target_roles, audit)
                 for m in MODELS}
        cells = []
        for (r, s), (n, *counts) in observed[label].items():
            iid_products = insert_indel(bridge.reference.event_masses(packed[r], packed[s], graph, audit))
            delta = {m: event_shift(params[m], role_id[r], role_id[s], array, edges, audit)
                     for m in MODELS}
            expected = {}
            for m in MODELS:
                for event in BLOCKED[m]:
                    assert delta[m][EVENTS.index(event)] <= 1e-12
                weight = (cap / capacity[m])**2 / 3
                expected[m] = [p/(Q*Q) + d*weight for p, d in zip(iid_products, delta[m], strict=True)]
                assert all(-1e-12 <= v <= 1+1e-12 for v in expected[m])
            cells.append(dict(roles=[r, s], n=n, observed=counts, independent=iid_products,
                              own_max_activity_delta=delta, expected=expected))
        row["panels"][label] = dict(caps=capacity, common_cap=cap, gains=gains, cells=cells)
        budget()
    return row

def group_totals(parts, label):
    parts = [p for p in parts if p["pairs"]]
    if not parts:
        return None
    counts = sum(p["pairs"] for p in parts)
    slots = sum(p["familiar"] for p in parts)
    values = [p["panels"][label] for p in parts]
    cells = [c for p in values for c in p["cells"]]
    assert sum(c["n"] for c in cells) == counts
    observed = [sum(c["observed"][k] for c in cells) for k in range(len(EVENTS))]
    independent = [sum(c["n"] * c["independent"][k] for c in cells) for k in range(len(EVENTS))]
    predicted = {"IID": [x / (Q * Q) for x in independent]}
    ceiling = {}
    for m in MODELS:
        predicted[m] = [fsum(c["n"] * c["expected"][m][k] for c in cells) for k in range(len(EVENTS))]
        ceiling[m] = [predicted["IID"][k] + fsum(
            max(0.0, fsum(c["n"] * c["own_max_activity_delta"][m][k] for c in p["cells"]))
            for p in values) for k in range(len(EVENTS))]
    differences = sum(abs(p["gains"][MODELS[0]] - p["gains"][MODELS[1]]) > 1e-9 for p in values)
    return dict(pairs=counts, slots=slots, parts=len(parts), changes=differences, observed=observed,
                gains=[fsum(p["gains"][m] for p in values) / slots for m in MODELS],
                independent=independent, predicted=predicted, ceilings=ceiling)


def has_location(groups, indexes):
    totals = [sum(r["observed"][k] for k in indexes) for r in groups.values()]
    n = sum(totals)
    m = sum(x > 0 for x in totals)
    return dict(observed=n, groups=m, passes=n >= 50 and m >= 15)


def panel_summary(ledger, label, seed, audit):
    groups = {
        g: total for g, pages in ledger.items()
        if (total := group_totals([s for p in pages.values() for s in p["parts"]], label)) is not None
    }
    rows = list(groups.values())
    support = dict(groups=len(rows), pairs=sum(r["pairs"] for r in rows), slots=sum(r["slots"] for r in rows),
                   parts=sum(r["parts"] for r in rows), changed_parts=sum(r["changes"] for r in rows),
                   changed_groups=sum(r["changes"] > 0 for r in rows))
    supported = support["groups"] >= 25 and support["pairs"] >= 5000
    support["rate_passes"] = supported
    support["score_passes"] = supported and support["changed_parts"] >= 50 and support["changed_groups"] >= 15
    location = {e: has_location(groups, [k]) for k, e in enumerate(EVENTS) if e in EDGES}
    unions = {m: [EVENTS.index(e) for e in BLOCKED[m]] for m in MODELS}
    blocked = {m: has_location(groups, ids) for m, ids in unions.items()}
    output = dict(support=support, group_rows=groups, location_support=location, blocked_support=blocked,
                  decision="UNASSESSABLE")
    if not supported:
        return output
    interval = roles.inference.interval
    results = {}
    if support["score_passes"]:
        direction = interval({g: r["gains"][0] - r["gains"][1] for g, r in groups.items()}, seed, audit, .01)
        gains = {m: interval({g: r["gains"][k] for g, r in groups.items()}, seed + 1 + k, audit, .01)
                 for k, m in enumerate(MODELS)}
        results = dict(direction=direction, gains=gains)
    diagnostics = {}
    calibration = {}
    for i, m in enumerate(("IID", *MODELS)):
        diagnostics[m] = {
            e: interval({g: 1000 * (r["observed"][k] - r["predicted"][m][k]) / r["pairs"]
                         for g, r in groups.items()}, seed + 3 + i * len(EVENTS) + k, audit, 1)
            for k, e in enumerate(EVENTS) if e not in EDGES or location[e]["passes"]
        }
        base_items = [diagnostics[m][e] for e in EVENTS[:3]]
        calibration[m] = ("CALIBRATED" if all(x["equivalent"] for x in base_items) else
                          "MISMATCH" if any(x["positive"] or x["negative"] for x in base_items) else "OPEN")
    capacity = {}
    forbidden = {}
    for i, m in enumerate(MODELS):
        capacity[m] = interval({g: 1000 * (r["observed"][2] - r["ceilings"][m][2]) / r["pairs"]
                                for g, r in groups.items()}, seed + 24 + i, audit, 1)
        if blocked[m]["passes"]:
            indices = unions[m]
            residuals = {}
            for g, r in groups.items():
                baseline = fsum(r["predicted"]["IID"][k] for k in indices)
                upper = fsum(r["ceilings"][m][k] for k in indices)
                assert abs(baseline - upper) < 1e-10
                residuals[g] = 1000 * (sum(r["observed"][k] for k in indices) - baseline) / r["pairs"]
            forbidden[m] = interval(residuals, seed + 26 + i, audit, 1)
    if support["score_passes"]:
        d = results["direction"]
        chosen = MODELS[0] if d["positive"] else MODELS[1] if d["negative"] else None
        output["decision"] = (chosen if chosen and results["gains"][chosen]["positive"]
                              and calibration[chosen] == "CALIBRATED" else "OPEN")
    return output | results | dict(residuals=diagnostics, calibration=calibration,
                                  indel_capacity=capacity, forbidden_capacity=forbidden)


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for i, view in enumerate(VIEWS):
        canonical, reverse = {}, {}
        pages = defaultdict(lambda: defaultdict(list))
        for locus, row in sorted(entries[view].items()):
            bridge.remember(zip(row["tokens"], row["units"], strict=True), canonical, reverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus, row["tokens"]))
        alphabet = {c: chr(0xe000 + j) for j, c in enumerate(sorted({c for w in canonical.values() for c in w}))}
        ledger, fold_summary = {}, {}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([x for g, ps in pages.items() if folds[g] != f for rows in ps.values() for x in rows])
            words = sorted(fit.familiar)
            word_id = {w: j for j, w in enumerate(words)}
            old, meta = bridge.graph_pair(words, canonical, alphabet, audit)
            tables = dict(zip(MAPS, ({w: tuple(w) for w in words}, canonical), strict=True))
            graph = {m: classify_graph(old[m], tables[m], audit) for m in MAPS}
            graph_inputs = {m: (g, prior.event_indexes(g, words, word_id, audit)) for m, g in graph.items()}
            options = {m: {a: projections(words, tables[m], a) for a in MODELS} for m in MAPS}
            fold_summary[str(f)] = meta | dict(indel_placement={
                m: list(map(len, g.edges[1:])) for m, g in graph.items()
            })
            checkpoint(dict(view=view, stage="FROZEN_FOLD_MODELS", fold=f, types=len(words)))
            for g, ps in sorted(pages.items()):
                if folds[g] != f:
                    continue
                output = ledger[g] = {}
                for p, rows in ps.items():
                    frame = ref.parity.divide(rows, audit)
                    eligible = [[x for x in side if x.word in fit.familiar] for side in frame] if frame else []
                    output[p] = dict(original_slots=len(rows), parts=[
                        analyze_part(seq, eligible[1-j], fit, options, graph_inputs, words, word_id, audit, budget)
                        for j, seq in enumerate(eligible)
                    ])
                checkpoint(dict(view=view, stage="GROUP_COMPLETE", group=g, fold=f, pages=len(ps)))
        findings = {m: panel_summary(ledger, m, 2026000 + 100 * i + 50 * j, audit) for j, m in enumerate(MAPS)}
        support = [tuple(row["support"][k] for k in ("groups", "pairs", "parts", "slots")) for row in findings.values()]
        assert support[0] == support[1]
        if not owned:
            assert support[0] == {"ZL_EVA": (30, 30633, 99, 3725), "IT_EVA": (42, 220169, 150, 11085)}[view]
        views[view] = dict(ledger=ledger, panels=findings, fits=fold_summary, mapping_sha=sha256(
            encode(sorted(canonical.items()))).hexdigest())
    verdicts = [p["decision"] for d in views.values() for p in d["panels"].values()]
    outcome = ("UNASSESSABLE" if "UNASSESSABLE" in verdicts else
               verdicts[0] if len(set(verdicts)) == 1 and verdicts[0] in MODELS else "OPEN")
    return dict(outcome=outcome, views=views, source_policy_counts=policy, protected_access=False)

def exact_ratio(config, profile, cap, target, roles_):
    """Enumerate small-vector states as exact rational polynomials."""
    indexes, weights, _ = [x.tolist() if hasattr(x, "tolist") else x for x in config]
    levels, common, pool = [x.tolist() if hasattr(x, "tolist") else x for x in profile]
    result = Fraction(0)
    for u, mass in enumerate(common):
        coefficients = [Fraction(1)]
        for w, r in zip(target, roles_, strict=True):
            slope = sum(Fraction(cap * n, 2 * levels[r][k]) * (int(u == k) - Fraction(common[k], pool))
                        for k, n in zip(indexes[w], weights[w], strict=True))
            terms = [Fraction(0)] * (len(coefficients) + 1)
            for j, c in enumerate(coefficients):
                terms[j] += c
                terms[j + 1] += c * slope
            coefficients = terms
        result += Fraction(mass, pool) * sum(c / (j + 1) for j, c in enumerate(coefficients))
    return result


def qualify():
    words = sorted(("a", "ab", "ba", "bb", "bbb", "axb"))
    oid = {w: k for k, w in enumerate(words)}
    table = {w: tuple(w) for w in words}
    examples = [("a", "ba"), ("a", "ab"), ("bb", "bbb"), ("ab", "axb")]
    for k, (a, b) in enumerate(examples):
        for audit in (False, True):
            assert placement(table[a], table[b], audit) == k
    matrix = np.asarray([[1, 2, 1, 2, 1, 3], [3, 1, 2, 1, 1, 2]], dtype=np.int64) * (Q // 10)
    options = {m: projections(words, table, m) for m in MODELS}
    profiles = {m: projected(matrix, *options[m]) for m in MODELS}
    cap = min(f[2] for f in profiles.values())
    assert 0 < cap < 2 * Q
    check_count = 0
    indexes = np.array([0, 1, 0])
    for arm_i, m in enumerate(MODELS):
        config = options[m]
        p = profiles[m]
        checked = [Fraction(0)] * len(words)
        for target in product(range(len(words)), repeat=3):
            ratio = exact_ratio(config, p, cap, target, indexes.tolist())
            iid = Fraction(1)
            for w, r in zip(target, indexes, strict=True):
                iid *= Fraction(int(matrix[r, w]), Q)
            checked[target[-1]] += iid * ratio
            for audit in (False, True):
                g = vector_gain(config, p, cap, np.array(target), indexes, audit)
                assert abs(exp2(g) - float(ratio)) < 1e-12
                assert vector_gain(config, p, 0, np.array(target), indexes, audit) == 0
                check_count += 1
        assert checked == [Fraction(int(x), Q) for x in matrix[0]]
        deltas = []
        for a, b in examples:
            left, right = oid[a], oid[b]
            direct = Fraction(int(matrix[0, left]) * int(matrix[1, right]), Q * Q)
            known = 3 * direct * (exact_ratio(config, p, p[2], [left, right], [0, 1]) - 1)
            event = (np.array([left]), np.array([right]))
            # The two preceding identical entries stand in for exact and substitution.
            for audit in (False, True):
                value = event_shift(capacity_parameters(config, p), 0, 1, matrix, [event] * 6, audit)[3]
                assert abs(value - float(known)) < 1e-12
            deltas.append(known)
        assert deltas[arm_i] > 0 and deltas[1 - arm_i] < 0 and deltas[3] < 0
        assert deltas[2] > 0

    # Small high-information cases have opposite directions with the same q.
    small = sorted(("ba", "ab", "a", "d"))
    table = {w: tuple(w) for w in small}
    opts = {m: projections(small, table, m) for m in MODELS}
    uniform = np.full((2, len(small)), Q // len(small), dtype=np.int64)
    p = {m: projected(uniform, *opts[m]) for m in MODELS}
    for i, word in enumerate(("ba", "ab")):
        t = np.tile([small.index("a"), small.index(word)], 30)
        r = np.tile([0, 1], 30)
        for audit in (False, True):
            scores = [vector_gain(opts[m], p[m], 2 * Q, t, r, audit) / len(t) for m in MODELS]
            assert scores[i] > .02 and scores[i] - scores[1-i] > .02
    return check_count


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
                path=path, sha256=digest, role="DERIVED_E008_TRAIN_ONLY"))
            consumed.append(path)
            raw = markers.edits.read_archive(path, digest, True)
            result = evaluate(raw, split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def recovery_fixture():
    """Plant all four endpoint-placement classes in both unit maps."""
    planted = ("ab", "dab", "def", "defa", "nn", "nnn", "xy", "xay")
    letters = list("abcdefghijklmnopqrstuvwxyz") + ["ckh", "ch", "sh"]
    table = dict(zip(letters, "123456789abcdefghijklmnopqrstuvwxyz"[:len(letters)], strict=True))
    for row, split, folds in bridge.fixture():
        page_name, line_no = row["locus_id"].split(".")
        start = (3 * int(line_no) + int(page_name[1:-1]) + 2 * (page_name.endswith("v"))) % len(planted)
        tokens = row["tokens"].copy()
        units = row["units"].copy()
        spans = row["spans"].copy()
        for i, slot in enumerate((0, 2, 4, 6)):
            word = planted[(start + i) % len(planted)]
            tokens[slot] = word
            rendering = bridge.codes(word, table)
            units[slot] = ["A" + letter for _, _, letter in rendering]
            spans[slot] = [dict(start=lo, end=hi, code="A" + letter, rule_line=1)
                           for lo, hi, letter in rendering]
        yield row | dict(tokens=tokens, units=units, spans=spans), split, folds


def owned(recovery=False):
    folder = OUT + "/owned/" + str(time.time_ns())
    base.write(folder + "/started.json", dict(source_payload_reads=0, numpy=np.__version__, recovery=recovery))
    try:
        checks = qualify()
        path = folder + "/invented.jsonl.gz"
        with gzip.open(ROOT / path, "xb") as stream:
            rows = recovery_fixture() if recovery else bridge.fixture()
            for rec, split, folds in rows:
                stream.write(encode(rec))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, folder, audit, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        data = base.readgz(folder + "/producer.json.gz")
        assert all(p["support"]["rate_passes"] and p["support"]["score_passes"]
                   for v in data["views"].values() for p in v["panels"].values())
        if recovery:
            assert all(all(coverage["passes"] for coverage in p["location_support"].values())
                       for v in data["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(folder + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                    error=str(error), source_payload_reads=0))
        raise
    base.write(folder + "/qualification.json", dict(status="PASS", source_payload_reads=0,
        complete=receipt, exact_vector_checks=checks, controlled_indels=4, recovery=recovery,
        controls=["all four placement classes", "preserved whole-word marginals and exact vectors",
                  "opposed edge scores", "activity endpoints and blocked indel lifts", "both full invented phases"]))
    print(folder + "/qualification.json")


def main():
    assert np.__version__ == prior.NUMPY_VERSION
    if sys.argv[1:] in (["--owned"], ["--owned-recovery"]):
        owned(sys.argv[1] == "--owned-recovery")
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
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, "--audit" in sys.argv, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
