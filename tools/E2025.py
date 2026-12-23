"""Compare two projected shared-word laws at fixed whole-word probabilities."""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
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
from tools import E2010 as bridge

base, page, encode = bridge.base, bridge.page, bridge.encode
ref, markers, roles = bridge.ref, bridge.markers, bridge.roles
SOURCE, VIEWS, Q, MAPS = bridge.SOURCE, bridge.VIEWS, bridge.Q, bridge.LABELS
MODELS = ("RETAIN_SUFFIX", "RETAIN_PREFIX")
EVENTS = ("EXACT", "SUBSTITUTION", "INDEL")
OUT = "results/E2025"
REG = "data/metadata/E2025_registration.json"
PROTOCOL = "experiments/E2025_PROJECTED_SHARED_BASE_PROTOCOL.md"
CODE = "tools/E2025.py"
HARD_SECONDS = 600
NUMPY_VERSION = "2.3.2"


def partition(words, units, trim):
    """Return canonical partition numbers in common sorted word order."""
    labels = {}
    indexes = []
    for word in words:
        seq = units[word]
        if len(seq) < 3:
            key = (False, seq)
        else:
            key = (True, seq[2:] if trim == "RETAIN_SUFFIX" else seq[:-2])
        indexes.append(labels.setdefault(key, len(labels)))
    return np.array(indexes, dtype=np.intp)


def projected(packed, index):
    bins = int(max(index)) + 1
    rows = np.zeros((len(packed), bins), dtype=np.int64)
    for row, q in zip(rows, packed, strict=True):
        np.add.at(row, index, q)
    assert np.all(rows > 0) and np.all(np.sum(rows, axis=1) == Q)
    common = np.min(rows, axis=0)
    return rows, common, int(np.sum(common))


@lru_cache(maxsize=24)
def quadrature(order):
    x, weight = np.polynomial.legendre.leggauss(order)
    assert np.all(weight > 0) and abs(float(np.sum(weight)) - 2) < 1e-12
    return (x + 1) / 2, weight / 2


def vector_gain(index, levels, common, pool, cap, targets, role_ids, audit):
    if not cap:
        return 0.0
    keys, inverse = np.unique(index[targets], return_inverse=True)
    chosen = index[targets]
    outside = (pool - int(np.sum(common[keys]))) / pool
    weights = np.concatenate(([outside], common[keys] / pool))
    p = levels[role_ids, chosen]
    strength, w = quadrature((len(targets) + 2) // 2 + (2 if audit else 0))
    strength = strength * cap
    ratio = common[chosen] / p
    if audit:
        stride = (1 - ratio)[None, :] * (strength / pool)[:, None]
        plain = (1 - strength / pool)[:, None] + stride
        chosen_log = np.log(plain + strength[:, None] / p)
        other_log = np.log(plain)
        grouped = np.stack([np.bincount(inverse, weights=row, minlength=len(keys))
                            for row in chosen_log - other_log])
    else:
        plain = strength[:, None] / pool * ratio
        other_log = np.log1p(-plain)
        chosen_log = np.log1p(strength[:, None] / p - plain)
        totals = np.zeros((len(keys), len(strength)))
        np.add.at(totals, inverse, (chosen_log - other_log).T)
        grouped = totals.T
    assert np.all(np.isfinite(grouped)) and np.all(np.isfinite(other_log))
    state_gains = np.concatenate((np.zeros((len(strength), 1)), grouped), axis=1)
    base_log = np.sum(other_log, axis=1)
    mixture = state_gains[:, weights > 0] + np.log(weights[weights > 0])[None, :]
    joint = base_log + np.logaddexp.reduce(mixture, axis=1)
    return float(np.logaddexp.reduce(joint + np.log(w)) / np.log(2))


def event_indexes(graph, words, word_id, audit):
    diag = np.arange(len(words), dtype=np.intp)
    result = [(diag, diag)]
    for edges, neighbors in zip(graph.edges, graph.neighbors, strict=True):
        pairs = [(word_id[a], word_id[b]) for a in words for b in neighbors.get(a, ())] if audit else [
            (word_id[a], word_id[b]) for a, b in edges
        ] + [(word_id[b], word_id[a]) for a, b in edges]
        left, right = np.asarray(pairs, dtype=np.intp).reshape(-1, 2).T
        result.append((left, right))
    return result


def expected(index, levels, common, pool, cap, a, b, event_edges, packed, audit):
    if not cap:
        return [float(np.sum((packed[a, l] / Q) * (packed[b, r] / Q))) for l, r in event_edges]
    distribution = common / pool
    if audit:
        ax = (packed[a] / Q) / levels[a, index]
        bx = (packed[b] / Q) / levels[b, index]
    result = []
    for left, right in event_edges:
        k, l = index[left], index[right]
        pair = (packed[a, left] / Q) * (packed[b, right] / Q)
        diagonal = (k == l) * distribution[k]
        mixed = distribution[k] * distribution[l]
        if audit:
            centered = (ax[left] * bx[right]) * (diagonal - mixed)
            mass = fsum(map(float, pair)) + (cap * cap / 3) * fsum(map(float, centered))
        else:
            ratio = (cap / levels[a, k]) * (cap / levels[b, l])
            mass = float(np.sum(pair * (1 + ratio * (diagonal - mixed) / 3)))
        assert 0 <= mass <= 1 + 1e-12
        result.append(mass)
    return result


def part(target, donors, fit, maps, graphs, words, word_id, audit, budget):
    obs = {
        name: {key: value for key, value in roles.role_counts(target, graph, audit).items() if key[0] != key[1]}
        for name, (graph, _) in graphs.items()
    }
    n = sum(row[0] for row in obs[MAPS[0]].values())
    row = dict(pairs=n, familiar=len(target), panels={},
               target_sha=sha256(encode([(x.line, x.index, x.cell[1]) for x in target])).hexdigest())
    if not n:
        assert not obs[MAPS[1]]
        return row
    assert {k: v[:2] for k, v in obs[MAPS[0]].items()} == {k: v[:2] for k, v in obs[MAPS[1]].items()}
    available = sorted({x.cell[1] for x in target})
    role_id = {r: i for i, r in enumerate(available)}
    q = ref.local_profiles(donors, fit, available, audit)
    packed = {r: bridge.bound.fitpack.integer_law(p, audit) for r, p in q.items()}
    array = np.asarray([[packed[r][w] for w in words] for r in available], dtype=np.int64)
    assert np.all(array > 0)
    targets = np.array([word_id[x.word] for x in target])
    role_ids = np.array([role_id[x.cell[1]] for x in target])
    row["marginal_sha"] = sha256(encode([(r, [packed[r][w] for w in words]) for r in available])).hexdigest()
    row["iid_log2"] = fsum(log2(packed[x.cell[1]][x.word] / Q) for x in target)
    for label in MAPS:
        graph, edge_lists = graphs[label]
        indexes = maps[label]
        data = {name: projected(array, indexes[name]) for name in MODELS}
        caps = {name: values[2] for name, values in data.items()}
        cap = min(caps.values())
        different = bool(cap and not np.array_equal(*(indexes[m] for m in MODELS)))
        gains = {m: vector_gain(indexes[m], *data[m], cap, targets, role_ids, audit) for m in MODELS}
        cells = []
        for (r, s), (count, *observed) in obs[label].items():
            old = bridge.reference.event_masses(packed[r], packed[s], graph, audit)
            predictions = {
                m: expected(indexes[m], *data[m], cap, role_id[r], role_id[s], edge_lists, array, audit)
                for m in MODELS
            }
            cells.append(dict(roles=[r, s], n=count, observed=observed, independent=old, rates=predictions))
        row["panels"][label] = dict(caps=caps, common_cap=cap, support_difference=different, gains=gains, cells=cells)
        budget()
    return row


def group_totals(parts, label):
    p = [part for part in parts if part["pairs"]]
    n = sum(part["pairs"] for part in p)
    slots = sum(part["familiar"] for part in p)
    if not n:
        return None
    cells = [cell for part in p for cell in part["panels"][label]["cells"]]
    assert n == sum(row["n"] for row in cells)
    gains = [fsum(part["panels"][label]["gains"][m] for part in p) / slots for m in MODELS]
    model_change = sum(part["panels"][label]["support_difference"] for part in p)
    score_change = sum(abs(part["panels"][label]["gains"][MODELS[0]] -
                           part["panels"][label]["gains"][MODELS[1]]) > 1e-9 for part in p)
    observed = [sum(cell["observed"][j] for cell in cells) for j in range(3)]
    predicted = dict(IID=[sum(cell["n"] * cell["independent"][j] for cell in cells) / (Q * Q)
                          for j in range(3)])
    predicted.update({m: [fsum(cell["n"] * cell["rates"][m][j] for cell in cells) for j in range(3)] for m in MODELS})
    return dict(pairs=n, slots=slots, parts=len(p), model_change=model_change, score_change=score_change,
                gains=gains, observed=observed, predicted=predicted)


def panel_summary(ledger, label, seed, audit):
    groups = {
        g: total for g, pages in ledger.items()
        if (total := group_totals([s for p in pages.values() for s in p["parts"]], label)) is not None
    }
    rows = list(groups.values())
    support = dict(groups=len(rows), pairs=sum(row["pairs"] for row in rows), slots=sum(row["slots"] for row in rows),
                   parts=sum(row["parts"] for row in rows))
    for key in ("model_change", "score_change"):
        support[key] = [sum(row[key] for row in rows), sum(row[key] > 0 for row in rows)]
    support["passes"] = (support["groups"] >= 25 and support["pairs"] >= 5000
                         and all(support[key][0] >= 50 and support[key][1] >= 15
                                 for key in ("model_change", "score_change")))
    output = dict(support=support, groups=groups, decision="UNASSESSABLE")
    if not support["passes"]:
        return output
    interval = roles.inference.interval
    direction = interval({g: row["gains"][0] - row["gains"][1] for g, row in groups.items()}, seed, audit, .01)
    gains = {m: interval({g: row["gains"][i] for g, row in groups.items()}, seed + 1 + i, audit, .01)
             for i, m in enumerate(MODELS)}
    residual = {}
    statuses = {}
    for i, m in enumerate(("IID", *MODELS)):
        metrics = residual[m] = {
            e: interval({g: 1000 * (row["observed"][k] - row["predicted"][m][k]) / row["pairs"]
                         for g, row in groups.items()}, seed + 3 + i * 3 + k, audit, 1)
            for k, e in enumerate(EVENTS)
        }
        statuses[m] = ("CALIBRATED" if all(x["equivalent"] for x in metrics.values()) else
                       "MISMATCH" if any(x["positive"] or x["negative"] for x in metrics.values()) else "OPEN")
    winner = MODELS[0] if direction["positive"] else MODELS[1] if direction["negative"] else None
    if winner is not None and gains[winner]["positive"] and statuses[winner] == "CALIBRATED":
        decision = winner
    else:
        decision = "OPEN"
    return output | dict(direction=direction, gains=gains, residuals=residual, calibration=statuses, decision=decision)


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
            graphs, meta = bridge.graph_pair(words, canonical, alphabet, audit)
            graphs = {name: (graphs[name], event_indexes(graphs[name], words, word_id, audit)) for name in MAPS}
            maps = {name: {m: partition(words, table, m) for m in MODELS}
                    for name, table in zip(MAPS, ({w: tuple(w) for w in words}, canonical), strict=True)}
            fold_summary[str(f)] = meta | dict(bases={t: {m: 1 + int(max(a)) for m, a in b.items()} for t, b in maps.items()})
            checkpoint(dict(view=view, stage="FROZEN_FOLD_MODELS", fold=f, types=len(words)))
            for g, ps in sorted(pages.items()):
                if folds[g] != f:
                    continue
                output = ledger[g] = {}
                for p, rows in ps.items():
                    frame = ref.parity.divide(rows, audit)
                    eligible = [[x for x in side if x.word in fit.familiar] for side in frame] if frame else []
                    output[p] = dict(original_slots=len(rows), parts=[
                        part(seq, eligible[1-j], fit, maps, graphs, words, word_id, audit, budget)
                        for j, seq in enumerate(eligible)
                    ])
                checkpoint(dict(view=view, stage="GROUP_COMPLETE", group=g, fold=f, pages=len(ps)))
        panels = {m: panel_summary(ledger, m, 2025000 + 100 * i + 50 * j, audit) for j, m in enumerate(MAPS)}
        new, old = (p["support"] for p in panels.values())
        assert (new["pairs"], new["groups"], new["slots"], new["parts"]) == (
            old["pairs"], old["groups"], old["slots"], old["parts"])
        if not owned:
            assert (new["pairs"], new["groups"]) == {"ZL_EVA": (30633, 30), "IT_EVA": (220169, 42)}[view]
        views[view] = dict(ledger=ledger, panels=panels, fits=fold_summary, mapping_sha=sha256(
            encode(sorted(canonical.items()))).hexdigest())
    verdicts = [p["decision"] for data in views.values() for p in data["panels"].values()]
    outcome = ("UNASSESSABLE" if "UNASSESSABLE" in verdicts else
               verdicts[0] if len(set(verdicts)) == 1 and verdicts[0] in MODELS else "OPEN")
    return dict(outcome=outcome, views=views, source_policy_counts=policy, protected_access=False)

def exact_ratio(index, levels, common, cap, targets, role_ids):
    """Integrate the rational product by coefficient expansion on small controls."""
    pool = sum(common)
    result = Fraction(0)
    for u, numerator in enumerate(common):
        weight = Fraction(numerator, pool)
        coeffs = [Fraction(1)]
        for w, role in zip(targets, role_ids, strict=True):
            k = index[w]
            slope = Fraction(cap, levels[role][k]) * (int(u == k) - Fraction(common[k], pool))
            terms = [Fraction(0)] * (len(coeffs) + 1)
            for j, c in enumerate(coeffs):
                terms[j] += c
                terms[j + 1] += c * slope
            coeffs = terms
        result += weight * sum(c / (j + 1) for j, c in enumerate(coeffs))
    return result


def qualify():
    words = sorted(("aau", "aav", "bbu", "bbv"))
    units = {w: tuple(w) for w in words}
    indexes = {m: partition(words, units, m) for m in MODELS}
    profiles = np.array([[2, 3, 3, 2], [4, 1, 2, 3]], dtype=np.int64) * (Q // 10)
    projected_profiles = {m: projected(profiles, a) for m, a in indexes.items()}
    cap = min(data[2] for data in projected_profiles.values())
    assert cap == 9 * Q // 10
    check_count = 0
    for name in MODELS:
        index = indexes[name]
        levels, common, pool = projected_profiles[name]
        exact_index = index.tolist()
        exact_levels = levels.tolist()
        exact_common = common.tolist()
        role_ids = np.array([0, 1, 0])
        marginal = [Fraction(0)] * 4
        for sequence in product(range(4), repeat=3):
            ratio = exact_ratio(exact_index, exact_levels, exact_common, cap, sequence, role_ids.tolist())
            iid = Fraction(1)
            for r, word in zip(role_ids.tolist(), sequence, strict=True):
                iid *= Fraction(int(profiles[r, word]), Q)
            marginal[sequence[2]] += ratio * iid
            for audit in (False, True):
                actual = vector_gain(index, levels, common, pool, cap, np.array(sequence), role_ids, audit)
                assert abs(exp2(actual) - float(ratio)) < 1e-12
                assert vector_gain(index, levels, common, pool, 0, np.array(sequence), role_ids, audit) == 0
                check_count += 1
        assert marginal == [Fraction(int(p), Q) for p in profiles[0]]
        edges = [[(w, w) for w in range(4)], [(0, 1), (1, 0), (0, 2), (2, 0)], [(1, 3), (3, 1)]]
        event_edges = [np.asarray(pairs).T for pairs in edges]
        exact_mass = []
        for pairs in edges:
            mass = Fraction(0)
            for a, b in pairs:
                ratio = exact_ratio(exact_index, exact_levels, exact_common, cap, [a, b], [0, 1])
                mass += ratio * Fraction(int(profiles[0, a]) * int(profiles[1, b]), Q * Q)
            exact_mass.append(mass)
        for audit in (False, True):
            actual = expected(index, levels, common, pool, cap, 0, 1, event_edges, profiles, audit)
            assert max(abs(a - float(b)) for a, b in zip(actual, exact_mass, strict=True)) < 1e-12

    uniform = np.full_like(profiles, Q // 4)
    models = {m: projected(uniform, a) for m, a in indexes.items()}
    found = []
    for x, y in ((0, 2), (0, 1)):
        targets = np.tile([x, y], 30)
        ids = np.tile([0, 1], 30)
        a, b = [vector_gain(indexes[m], *models[m], Q, targets, ids, False) for m in MODELS]
        assert max(a, b) / len(targets) > .1
        assert abs(a - b) / len(targets) > .1
        found.append(MODELS[0] if a > b else MODELS[1])
    assert tuple(found) == MODELS
    short = ("a", "aa", "aaa", "aba")
    for name in MODELS:
        ids = partition(short, {w: tuple(w) for w in short}, name)
        assert len(set(ids[:3])) == 3
    assert supports_no_difference()
    return check_count


def supports_no_difference():
    cell = dict(n=200, observed=[0, 0, 0], independent=[0, 0, 0],
                rates={m: [0.0, 0.0, 0.0] for m in MODELS})
    panel = dict(support_difference=False, gains={m: 0.0 for m in MODELS}, cells=[cell])
    part = dict(pairs=200, familiar=50, panels={"TYPED": panel})
    groups = {f"g{i}": {"p": {"parts": [part]}} for i in range(30)}
    output = panel_summary(groups, "TYPED", 2025099, False)
    assert output["support"]["pairs"] == 6000 and output["support"]["groups"] == 30
    return output["decision"] == "UNASSESSABLE"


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
            result = evaluate(markers.edits.read_archive(path, digest, True),
                              split, folds, audit, budget, checkpoint, owned)
        budget()
        assert len(encode(result)) < 4 * 1024**2
        receipt = page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
        return receipt
    except BaseException as error:
        base.write(f"{out}/{phase}_original_failure.json", dict(
            freeze=freeze, error_type=type(error).__name__, error=str(error), consumed=consumed,
            remaining_passes_retired=True, elapsed=time.monotonic() - start, peak_working_set_bytes=peak))
        raise


def owned():
    folder = OUT + "/owned/" + str(time.time_ns())
    base.write(folder + "/started.json", dict(source_payload_reads=0, numpy=np.__version__))
    try:
        checks = qualify()
        path = folder + "/invented.jsonl.gz"
        with gzip.open(ROOT / path, "xb") as stream:
            for r, split, folds in bridge.fixture():
                stream.write(encode(r))
        for audit in (False, True):
            receipt = run_once(path, base.sha(path), split, folds, folder, audit, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        data = base.readgz(folder + "/producer.json.gz")
        assert all(p["support"]["passes"] for v in data["views"].values() for p in v["panels"].values())
    except BaseException as error:
        base.write(folder + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                    error=str(error), source_payload_reads=0))
        raise
    base.write(folder + "/qualification.json", dict(status="PASS", source_payload_reads=0,
        complete=receipt, exact_vector_checks=checks,
        controls=["opposed edge directions", "exact role marginals and pair events",
                  "independent limit and no distinguishable bases", "both full invented phases"]))
    print(folder + "/qualification.json")


def main():
    assert np.__version__ == NUMPY_VERSION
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
    receipt = run_once(*next(iter(SOURCE.items())), split, folds, OUT, "--audit" in sys.argv, freeze)
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
