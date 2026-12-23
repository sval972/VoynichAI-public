"""Forecast additions and replacements at a single shared spelling span."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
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
from tools import E2026 as reference

prior = reference.prior
bridge, base, page, encode = reference.bridge, reference.base, reference.page, reference.encode
ref, markers, roles = reference.ref, reference.markers, reference.roles
SOURCE, VIEWS, Q, MAPS = reference.SOURCE, reference.VIEWS, reference.Q, reference.MAPS
MODELS = ("ADD", "REPLACE")
ARMS = ("IID", *MODELS)
EVENTS = ("EXACT", "SUBSTITUTION", "INDEL", "REPLACEMENT_ONLY")
OUT = "results/E2028"
REG = "data/metadata/E2028_registration.json"
PROTOCOL = "experiments/E2028_LOCAL_SPAN_LAWS_PROTOCOL.md"
CODE = "tools/E2028.py"
HARD_SECONDS = 1080


def projection(words, units, model):
    names = {}
    shares = []
    for w in words:
        seq = units[w]
        if len(seq) == 1:
            pieces = {(False, seq, ()): Fraction(1)}
        else:
            widths = [n for n in ((0, 1) if model == "ADD" else (1, 2)) if n < len(seq)]
            pieces = {}
            for n in widths:
                locations = len(seq) - n + 1
                prob = Fraction(1, len(widths) * locations)
                for i in range(locations):
                    pieces[True, seq[:i], seq[i+n:]] = prob
        assert sum(pieces.values()) == 1
        shares.append({names.setdefault(key, len(names)): p for key, p in pieces.items()})
    width = max(map(len, shares))
    slots = np.zeros((len(words), width), dtype=np.intp)
    mass = np.zeros(slots.shape, dtype=np.float64)
    for i, row in enumerate(shares):
        for j, (k, p) in enumerate(row.items()):
            slots[i, j], mass[i, j] = k, 2 * float(p)
    return (slots, mass, len(names)), shares


def fitted(packed, config):
    indices, weights, count = config
    probabilities = packed / Q
    levels = np.stack([
        np.bincount(indices.ravel(), weights=(q[:, None] * (weights / 2)).ravel(), minlength=count)
        for q in probabilities
    ])
    assert np.all(levels > 0) and np.all(np.abs(np.sum(levels, axis=1) - 1) < 1e-12)
    common = np.min(levels, axis=0)
    return levels, common, float(np.sum(common))


def vector_gain(config, profile, cap, target, role_ids, audit):
    if cap == 0:
        return 0.0
    indexes, raw_weights, _ = config
    levels, common, total = profile
    sites = indexes[target]
    weights = raw_weights[target] / 2
    live = weights > 0
    bases, inverse = np.unique(sites[live], return_inverse=True)
    if audit:
        unused = np.ones(len(common), dtype=bool)
        unused[bases] = False
        absent = float(np.sum(common[unused])) / total
    else:
        absent = 1 - fsum(map(float, common[bases])) / total
        assert absent >= -1e-12
        absent = max(0.0, absent)
    mass = np.concatenate(([absent], common[bases] / total))
    assert abs(float(np.sum(mass)) - 1) < 1e-12
    p = levels[role_ids[:, None], sites]
    x, weights_quadrature = prior.quadrature((len(target)+2)//2 + (2 if audit else 0))
    activity = x*cap
    proportion = activity / total
    if audit:
        complement = np.sum(weights * (1 - common[sites]/p), axis=1)
        plain = (1-proportion)[:, None] + proportion[:, None]*complement[None, :]
        log_plain = np.log(plain)
        activated = plain[:, :, None] + activity[:, None, None]*weights/p
        additions = (np.log(activated) - log_plain[:, :, None])[:, live]
        grouped = np.stack([np.bincount(inverse, weights=row, minlength=len(bases)) for row in additions])
    else:
        center = np.sum(weights*(common[sites]/p), axis=1)
        removed = proportion[:, None]*center[None, :]
        log_plain = np.log1p(-removed)
        optional = activity[:, None, None]*(weights/p)[None, :, :]
        additions = (np.log1p(optional-removed[:, :, None]) - log_plain[:, :, None])[:, live]
        bucket = np.zeros((len(bases), len(activity)))
        np.add.at(bucket, inverse, additions.T)
        grouped = bucket.T
    assert np.all(np.isfinite(grouped)) and np.all(np.isfinite(log_plain))
    shifts = np.column_stack([np.zeros(len(activity)), grouped])
    keep = mass > 0
    conditional = np.sum(log_plain, axis=1) + np.logaddexp.reduce(shifts[:, keep] + np.log(mass[keep]), axis=1)
    return float(np.logaddexp.reduce(conditional + np.log(weights_quadrature)) / np.log(2))


def new_graph(original, words, units, audit, budget):
    indels = {tuple(sorted(e)) for e in original.edges[1]}
    edges = set()
    if audit:
        lookup = {units[w]: w for w in words}
        alphabet = sorted({code for word in words for code in units[word]})
        for j, longer in enumerate(words):
            long = units[longer]
            if len(long) < 3:
                continue
            for i in range(len(long) - 1):
                left, right = long[:i], long[i+2:]
                for unit in alphabet:
                    shorter = lookup.get(left + (unit,) + right)
                    if shorter is not None:
                        edges.add(tuple(sorted((shorter, longer))))
            if j % 128 == 0:
                budget()
    else:
        by_hole = defaultdict(list)
        for word in words:
            short = units[word]
            if len(short) >= 2:
                for i in range(len(short)):
                    by_hole[short[:i], short[i+1:]].append(word)
        for j, word in enumerate(words):
            long = units[word]
            if len(long) >= 3:
                for i in range(len(long) - 1):
                    edges.update(tuple(sorted((w, word))) for w in by_hole.get((long[:i], long[i+2:]), ()))
            if j % 128 == 0:
                budget()
    edges.difference_update(indels)
    assert all(abs(len(units[a]) - len(units[b])) == 1 for a, b in edges)
    return bridge.graph_from((*original.edges, edges))


def matched_states(events, projections, audit, budget):
    matched = []
    for left, right in events:
        lp, rp, key, scale = [], [], [], []
        for index, (i, j) in enumerate(zip(left.tolist(), right.tolist(), strict=True)):
            if index % 4096 == 0:
                budget()
            x, y = projections[i], projections[j]
            shared = [k for k in sorted(x) if k in y] if audit else x.keys() & y.keys()
            for k in sorted(shared):
                lp.append(i)
                rp.append(j)
                key.append(k)
                scale.append(float(x[k] * y[k]))
        matched.append((*(np.array(a, dtype=np.intp) for a in (lp, rp, key)), np.array(scale)))
    return matched


def covariance(profile, centers, cells, overlaps, packed, a, b, audit):
    levels, common, total = profile
    dist = common / total
    denominator_a = total / levels[a]
    denominator_b = total / levels[b]
    q1, q2 = packed[a] / Q, packed[b] / Q
    values = []
    for (left, right), (x, y, latent, weight) in zip(cells, overlaps, strict=True):
        shared = q1[x] * q2[y] * weight * dist[latent] * denominator_a[latent] * denominator_b[latent]
        unshared = q1[left] * q2[right] * centers[a, left] * centers[b, right]
        if audit:
            value = fsum(map(float, shared)) - fsum(map(float, unshared))
        else:
            value = float(np.sum(shared) - np.sum(unshared))
        values.append(value)
    return values


def cross_counts(target, graph, audit):
    lines = defaultdict(lambda: defaultdict(Counter))
    inventory = defaultdict(Counter)
    for slot in target:
        r = slot.cell[1]
        lines[slot.line][r][slot.word] += 1
        if not audit:
            inventory[r][slot.word] += 1
    result = defaultdict(lambda: [0] * (1 + len(EVENTS)))
    if audit:
        for a, b in combinations(lines.values(), 2):
            for x, y in product(a, b):
                if x != y:
                    terms = roles.directed_mass(a[x], b[y], graph)
                    key = tuple(sorted((x, y)))
                    result[key] = [v + w for v, w in zip(result[key], terms, strict=True)]
    else:
        empty = Counter()
        for x, y in combinations(sorted(inventory), 2):
            terms = roles.directed_mass(inventory[x], inventory[y], graph)
            for line in lines.values():
                a, b = line.get(x, empty), line.get(y, empty)
                if a and b:
                    subt = roles.directed_mass(a, b, graph)
                    terms = [v - w for v, w in zip(terms, subt, strict=True)]
            if terms[0]:
                result[x, y] = terms
    assert all(min(v) >= 0 and sum(v[1:]) <= v[0] for v in result.values())
    return dict(sorted(result.items()))


def prepare_graphs(fit, units, canonical, alphabet, audit, budget):
    words = sorted(fit.familiar)
    ids = {w: i for i, w in enumerate(words)}
    old, meta = bridge.graph_pair(words, canonical, alphabet, audit)
    panels = {}
    for view, table in zip(MAPS, (units, canonical), strict=True):
        graph = new_graph(old[view], words, table, audit, budget)
        es = prior.event_indexes(graph, words, ids, audit)
        config = {}
        for m in MODELS:
            arrays, rows = projection(words, table, m)
            patterns = matched_states(es, rows, audit, budget)
            config[m] = arrays, patterns
        assert len(config["ADD"][1][-1][-1]) == 0
        assert len(config["REPLACE"][1][-1][-1]) >= len(es[-1][0])
        panels[view] = (graph, es, config)
    return words, ids, panels, meta | dict(extra_edges={v: len(g[0].edges[-1]) for v, g in panels.items()})


def part(target, donors, fit, words, word_id, graphs, audit, budget):
    observed = {v: cross_counts(target, graph[0], audit) for v, graph in graphs.items()}
    n = sum(x[0] for x in observed[MAPS[0]].values())
    out = dict(pairs=n, familiar=len(target),
               target_sha=sha256(encode([(x.line, x.index, x.cell[1]) for x in target])).hexdigest(), panels={})
    if not n:
        assert not observed[MAPS[1]]
        return out
    assert {k: c[:2] for k, c in observed[MAPS[0]].items()} == {k: c[:2] for k, c in observed[MAPS[1]].items()}
    order = sorted({x.cell[1] for x in target})
    role_id = {r: i for i, r in enumerate(order)}
    q = ref.local_profiles(donors, fit, order, audit)
    distributions = {r: bridge.bound.fitpack.integer_law(p, audit) for r, p in q.items()}
    packed = np.array([[distributions[r][w] for w in words] for r in order], dtype=np.int64)
    assert np.all(packed > 0)
    out["marginal_sha"] = sha256(encode([(r, [distributions[r][w] for w in words]) for r in order])).hexdigest()
    out["iid_log2"] = fsum(log2(distributions[x.cell[1]][x.word] / Q) for x in target)
    targets = np.array([word_id[x.word] for x in target])
    rids = np.array([role_id[x.cell[1]] for x in target])
    for name, (graph, edges, config) in graphs.items():
        prof = {m: fitted(packed, config[m][0]) for m in MODELS}
        caps = {m: prof[m][2] for m in MODELS}
        size = min(caps.values())
        centers = {m: reference.capacity_parameters(config[m][0], prof[m])[2] for m in MODELS}
        gain = {m: vector_gain(config[m][0], prof[m], size, targets, rids, audit) for m in MODELS}
        pairs = []
        for (a, b), (count, *obs) in observed[name].items():
            iid = bridge.reference.event_masses(distributions[a], distributions[b], graph, audit)
            lifts = {m: covariance(prof[m], centers[m], edges, config[m][1], packed, role_id[a], role_id[b], audit)
                     for m in MODELS}
            assert lifts["ADD"][-1] <= 1e-12
            predicted = {m: [i / (Q * Q) + d * ((size / caps[m])**2 / 3)
                             for i, d in zip(iid, lifts[m], strict=True)] for m in MODELS}
            assert all(-1e-12 <= p <= 1 + 1e-12 for x in predicted.values() for p in x)
            pairs.append(dict(roles=[a, b], n=count, observed=obs, independent=iid,
                              expected=predicted, own_max_activity_delta=lifts))
        out["panels"][name] = dict(caps=caps, common_cap=size, gains=gain, cells=pairs)
        budget()
    return out

def summarize_group(parts, label):
    active = [p for p in parts if p["pairs"]]
    if not active:
        return None
    choices = [p["panels"][label] for p in active]
    cells = [c for p in choices for c in p["cells"]]
    n = sum(row["n"] for row in cells)
    slots = sum(p["familiar"] for p in active)
    assert n == sum(p["pairs"] for p in active)
    width = len(EVENTS)
    obs = [sum(c["observed"][k] for c in cells) for k in range(width)]
    independent = [sum(c["independent"][k]*c["n"] for c in cells) for k in range(width)]
    predicted = dict(IID=[i / (Q*Q) for i in independent])
    cap = {}
    for m in MODELS:
        predicted[m] = [fsum(c["expected"][j]*c["n"] for c in cells) for j in range(width)]
        cap[m] = [predicted["IID"][j] + fsum(
            max(0.0, fsum(c["own_max_activity_delta"][m][j]*c["n"] for c in p["cells"]))
            for p in choices) for j in range(width)]
    gains = [fsum(p["gains"][m] for p in choices)/slots for m in MODELS]
    changes = sum(abs(p["gains"][MODELS[1]] - p["gains"][MODELS[0]]) > 1e-9 for p in choices)
    return dict(pairs=n, words=slots, parts=len(active), score_changes=changes,
                gains=gains, observed=obs, independent=independent, expected=predicted, capacity=cap)


def panel(ledger, label, seed, audit):
    groups = {}
    for g, pages in ledger.items():
        row = summarize_group([s for p in pages.values() for s in p["parts"]], label)
        if row:
            groups[g] = row
    data = list(groups.values())
    coverage = {k: sum(r[k] for r in data) for k in ("pairs", "words", "parts", "score_changes")}
    coverage.update(groups=len(data), change_groups=sum(r["score_changes"]>0 for r in data),
                    replacement_events=sum(r["observed"][-1] for r in data),
                    replacement_groups=sum(r["observed"][-1]>0 for r in data))
    coverage["rate_passes"] = coverage["pairs"] >= 5000 and coverage["groups"] >= 25
    coverage["score_passes"] = (coverage["rate_passes"] and coverage["score_changes"] >= 50
                                and coverage["change_groups"] >= 15)
    coverage["replacement_passes"] = (coverage["rate_passes"] and coverage["replacement_events"] >= 50
                                      and coverage["replacement_groups"] >= 15)
    out = dict(support=coverage, groups=groups, decision="UNASSESSABLE")
    if not coverage["rate_passes"]:
        return out
    interval = roles.inference.interval
    residuals, capacity = {}, {}
    indexes = range(len(EVENTS) if coverage["replacement_passes"] else len(EVENTS)-1)
    for i, m in enumerate(ARMS):
        residuals[m] = {EVENTS[j]: interval({
            g: 1000 * (r["observed"][j] - r["expected"][m][j]) / r["pairs"] for g, r in groups.items()
        }, seed + 3 + i*len(EVENTS) + j, audit, 1) for j in indexes}
    for i, m in enumerate(MODELS):
        metrics = [j for j in indexes if j >= 2]
        capacity[m] = {}
        for j in metrics:
            if m=="ADD" and j==3:
                assert all(abs(r["capacity"][m][j] - r["expected"]["IID"][j]) < 1e-10 for r in data)
            capacity[m][EVENTS[j]] = interval({
                g: 1000 * (r["observed"][j] - r["capacity"][m][j]) / r["pairs"] for g, r in groups.items()
            }, seed + 15 + i*2 + j-2, audit, 1)
    out.update(residuals=residuals, capacity=capacity)
    if coverage["score_passes"]:
        direction = interval({g: r["gains"][1] - r["gains"][0] for g, r in groups.items()}, seed, audit, .01)
        gains = {m: interval({g: r["gains"][i] for g, r in groups.items()}, seed+1+i, audit, .01)
                 for i, m in enumerate(MODELS)}
        out.update(direction=direction, gains=gains)
    if coverage["replacement_passes"]:
        status = {m: ("CALIBRATED" if all(v["equivalent"] for v in res.values()) else
                      "MISMATCH" if any(v["positive"] or v["negative"] for v in res.values()) else "OPEN")
                  for m, res in residuals.items()}
        out["calibration"] = status
        if coverage["score_passes"]:
            selected = "REPLACE" if direction["positive"] else "ADD" if direction["negative"] else None
            out["decision"] = (selected if selected and status[selected]=="CALIBRATED" and gains[selected]["positive"]
                               else "OPEN")
    return out


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    views = {}
    for v_i, view in enumerate(VIEWS):
        canonical, reverse = {}, {}
        pages = defaultdict(lambda: defaultdict(list))
        for locus, row in sorted(entries[view].items()):
            bridge.remember(zip(row["tokens"], row["units"], strict=True), canonical, reverse)
            pages[row["group"]][row["page"]].extend(ref.half.span(locus, row["tokens"]))
        literal = {w: tuple(w) for w in canonical}
        alphabet = {c: chr(0xe000+j) for j,c in enumerate(sorted({a for word in canonical.values() for a in word}))}
        ledger, metadata = {}, {}
        for f in sorted({folds[g] for g in pages}):
            fit = ref.hidden.WidthFit([x for g, ps in pages.items() if f != folds[g] for p in ps.values() for x in p])
            words, ids, graphs, details = prepare_graphs(fit, literal, canonical, alphabet, audit, budget)
            metadata[str(f)] = details
            checkpoint(dict(view=view, stage="FROZEN_FOLD_MODELS", fold=f, types=len(words)))
            for g, ps in sorted(pages.items()):
                if folds[g] != f:
                    continue
                current = ledger[g] = {}
                for p, rows in ps.items():
                    frame = ref.parity.divide(rows, audit)
                    eligible = [[x for x in side if x.word in fit.familiar] for side in frame] if frame else []
                    current[p] = dict(original_slots=len(rows), parts=[
                        part(target, eligible[1-i], fit, words, ids, graphs, audit, budget)
                        for i, target in enumerate(eligible)
                    ])
                checkpoint(dict(view=view, stage="GROUP_COMPLETE", group=g, fold=f, pages=len(ps)))
        findings = {map_: panel(ledger, map_, 2028000+100*v_i+50*i, audit) for i, map_ in enumerate(MAPS)}
        coverage = [tuple(row["support"][k] for k in ("groups", "pairs", "parts", "words")) for row in findings.values()]
        assert coverage[0] == coverage[1]
        if not owned:
            assert coverage[0] == {"ZL_EVA": (30,30633,99,3725), "IT_EVA": (42,220169,150,11085)}[view]
        views[view] = dict(ledger=ledger, panels=findings, fits=metadata, mapping_sha=sha256(
            encode(sorted(canonical.items()))).hexdigest())
    verdicts = [p["decision"] for v in views.values() for p in v["panels"].values()]
    overall = ("UNASSESSABLE" if "UNASSESSABLE" in verdicts else
               verdicts[0] if len(set(verdicts)) == 1 and verdicts[0] in MODELS else "OPEN")
    return dict(outcome=overall, views=views, source_policy_counts=policy, protected_access=False)

def rational_profile(packed, options):
    rows = []
    for role in packed.tolist():
        totals = defaultdict(Fraction)
        for numerator, choices in zip(role, options, strict=True):
            for k, p in choices.items():
                totals[k] += Fraction(numerator, Q)*p
        assert sum(totals.values()) == 1
        rows.append(totals)
    common = {k: min(row[k] for row in rows) for k in rows[0]}
    overlap = sum(common.values())
    return rows, {k: v/overlap for k,v in common.items()}, overlap


def rational_gain(options, profile, cap, targets, role_ids):
    levels, mass, _ = profile
    result = Fraction(0)
    for k, weight in mass.items():
        coefficients = [Fraction(1)]
        for w, r in zip(targets, role_ids, strict=True):
            table = options[w]
            expected = sum(p*mass[j]/levels[r][j] for j,p in table.items())
            slope = cap*(table.get(k, 0)/levels[r][k] - expected)
            out = [Fraction(0)]*(len(coefficients)+1)
            for i, c in enumerate(coefficients):
                out[i] += c
                out[i+1] += c*slope
            coefficients = out
        result += weight*sum(c/(i+1) for i,c in enumerate(coefficients))
    return result


def qualify():
    words = sorted(("ay", "cby", "aby", "dn", "ebn"))
    units = {w: tuple(w) for w in words}
    raw = ref.Graph(words, False)
    budget = lambda: None
    graph = new_graph(raw, words, units, False, budget)
    audited = new_graph(ref.Graph(words, True), words, units, True, budget)
    assert graph.edges == audited.edges
    assert ("ay", "cby") in graph.edges[-1] and ("dn", "ebn") in graph.edges[-1]
    indel = {"aby", "ay"}
    assert any(set(pair) == indel for pair in graph.edges[1])
    assert all(set(pair) != indel for pair in graph.edges[-1])
    stock = np.array([[1, 2, 2, 3, 2], [3, 1, 2, 1, 3]], dtype=np.int64)*(Q//10)
    inputs = {m: projection(words, units, m) for m in MODELS}
    profiles = {m:rational_profile(stock, rows) for m, (_,rows) in inputs.items()}
    numeric = {m:fitted(stock, config) for m, (config,_) in inputs.items()}
    c = min(p[2] for p in profiles.values())
    cap = min(p[2] for p in numeric.values())
    assert abs(float(c) - cap) < 1e-14
    marginal = {m:[Fraction(0)]*len(words) for m in MODELS}
    advantage = dict.fromkeys(MODELS, 0.)
    slots = [0, 1, 0]
    roster = np.array(slots)
    checks = 0
    for t in product(range(len(words)), repeat=3):
        base_mass = Fraction(1)
        for r,w in zip(slots,t,strict=True):
            base_mass *= Fraction(int(stock[r,w]),Q)
        values = {}
        for m in MODELS:
            config, rows = inputs[m]
            ratio = rational_gain(rows, profiles[m], c, t, slots)
            marginal[m][t[-1]] += base_mass*ratio
            values[m] = ratio
            for audit in (False,True):
                result = vector_gain(config,numeric[m],cap,np.array(t),roster,audit)
                assert abs(exp2(result)-float(ratio)) < 1e-12
                checks += 1
        diff = log2(float(values["ADD"]/values["REPLACE"]))
        advantage["ADD"] += float(base_mass*values["ADD"])*diff
        advantage["REPLACE"] -= float(base_mass*values["REPLACE"])*diff
    for m in MODELS:
        assert marginal[m] == [Fraction(int(v),Q) for v in stock[0]]
        assert advantage[m] > 1e-6
        config, rows = inputs[m]
        cases = prior.event_indexes(graph, words, {w:i for i,w in enumerate(words)}, True)
        overlap = matched_states(cases, rows, True, budget)
        centers = reference.capacity_parameters(config,numeric[m])[2]
        b = profiles[m][2]
        truth = []
        for first,second in cases:
            exact = Fraction(0)
            for a,z in zip(first.tolist(),second.tolist(),strict=True):
                prob = Fraction(int(stock[0,a])*int(stock[1,z]),Q*Q)
                exact += 3*prob*(rational_gain(rows,profiles[m],b,[a,z],[0,1])-1)
            truth.append(float(exact))
        for audit in (False, True):
            built = covariance(numeric[m],centers,cases,overlap,stock,0,1,audit)
            assert max(abs(a-b) for a,b in zip(built,truth,strict=True)) < 1e-12
        assert truth[-1] < 0 if m=="ADD" else truth[-1] > 0
    return dict(exact_vector_checks=checks, expected_score_advantage_when_true=advantage)


def fixture():
    forms = ("ay","cby","af","abf","dn","ebn","xf","xyf")
    letters = list("abcdefghijklmnopqrstuvwxyz") + ["ckh","ch","sh"]
    table = dict(zip(letters,"123456789abcdefghijklmnopqrstuvwxyz"[:len(letters)],strict=True))
    for row, split, folds in bridge.fixture():
        folio, index = row["locus_id"].split(".")
        shift = (3*int(index) + int(folio[1:-1]) + 2*(folio.endswith("v"))) % len(forms)
        words, units, spans = (row[k].copy() for k in ("tokens","units","spans"))
        for j,i in enumerate((0,2,4,6)):
            word = forms[(shift+j)%len(forms)]
            words[i] = word
            render = bridge.codes(word,table)
            units[i] = ["A"+c for _,_,c in render]
            spans[i] = [dict(start=a,end=b,code="A"+c,rule_line=1) for a,b,c in render]
        yield row | dict(tokens=words,units=units,spans=spans), split, folds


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



def owned():
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, numpy=np.__version__))
    try:
        checks = qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in fixture():
                f.write(encode(r))
        for audit in (False, True):
            receipt = run_once(p, base.sha(p), split, folds, out, audit, "0"*40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(x["support"][k] for k in ("rate_passes","score_passes","replacement_passes"))
                   for v in result["views"].values() for x in v["panels"].values())
    except BaseException as e:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(e).__name__,
                    error=str(e), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, complete=receipt,
        checks=checks, planted=["pure one-unit addition","one-to-two replacement","both full invented phases"]))
    print(out + "/qualification.json")


def main():
    assert np.__version__ == prior.NUMPY_VERSION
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
    r = run_once(*next(iter(SOURCE.items())), split, folds, OUT, "--audit" in sys.argv, freeze)
    print(json.dumps(r))


if __name__ == "__main__":
    main()
