"""Exact and one-sign reuse at the same stationary complete word law."""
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

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E2163 as previous, E2160 as joint
from tools.E2164_masked_q import (MaskedAtomicMass, conditional_redraw,
                                 corrected_mass, mask, membership_scales, shape)

SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
grouped, memory = previous.grouped, previous.memory
calibration_geometry = previous.calibration_geometry
OUT = "results/E2164"
REG = "data/metadata/E2164_registration.json"
PROTOCOL = "experiments/E2164_STATIONARY_ONE_SIGN_REDRAW_PROTOCOL.md"
CODE = "tools/E2164.py"
CAP = joint.CAP
MODELS = ("SHAPE", "INDEX", "EXACT", "REDRAW", "COMBINED")
PANELS = {"FULL": (1000, 20), "UNFAMILIAR": (150, 15), "MULTIVISIT": (500, 20)}
EVENTS = {
    "RECENT": (400, 20, F(3, 100)),
    "KNOWN": (400, 20, F(2, 100)),
    "ANY": (400, 20, F(2, 100)),
    "UNFAMILIAR_VARIANT": (400, 20, F(2, 100)),
    "OLDER_NOT_LAST": (400, 20, F(3, 100)),
}
CONTRASTS = {
    **{f"{name}_{other}": (i, j)
       for name, i in (("REDRAW", 3), ("COMBINED", 4))
       for other, j in (("INDEX", 1), ("EXACT", 2), ("SHAPE", 0))},
    "COMBINED_REDRAW": (4, 3),
}


def fitted(build, audit, budget):
    q, novel, masses, meta, _ = joint.previous.fitted(build, CAP, audit, budget)
    stock = {r["word"] for r in build}
    keys, sequences, _ = grouped.fragment_inventory(build, grouped.ALPHABET)
    assert sha256(encode(list(zip(keys, sequences, strict=True)))).hexdigest() == meta["grouped_fit"]["inventory_hash"]
    by_unit = {a: i for i, a in enumerate(keys)}
    engine = MaskedAtomicMass(sequences)
    by_role, scales, proof = {}, {}, {}
    for role, table in masses.items():
        shapes = {k[:3] for k in table}
        multi = {k: fsum(table[(*k, b)] for b in (False, True)) for k in sorted(shapes)}
        overflow = 1. - fsum(multi.values())
        assert overflow >= -1e-10
        units = [tuple(by_unit[u] for u in r["units"]) for r in build if r["role"] == role]
        starts, transitions = grouped.transitions(units, sequences, audit)
        by_role[role] = multi, starts, transitions[1]
        widths = meta["grouped_fit"]["widths"][role][2]
        raw_widths = meta["grouped_fit"]["atomic_widths"][role][1]
        known = meta["known_fraction"][role]
        scales[role] = [None] + [membership_scales(widths[i], raw_widths[i], known[i][1], known[i][-1])
                                for i in range(1, CAP + 1)]
        proof[role] = dict(shapes=[[list(k), v] for k, v in multi.items()], overflow=max(0., overflow),
                           novel=novel[role])
        budget()
    known_mask = defaultdict(list)
    for w in sorted(stock):
        for i in range(len(w)):
            known_mask[mask(w, i)].append(w)

    def score(word, role):
        p, b = q(word, role), by_role[role][0][shape(word)]
        assert 0. < p <= b + 1e-12 and 0. < b < 1.
        return p, b

    @lru_cache(maxsize=12000)
    def masked(word, role):
        length, qflag, yflag = shape(word)
        w, b = score(word, role)
        _, start, table = by_role[role]
        known_scale, novel_scale = scales[role][length]
        raw = engine.holes(word, start, table, audit)
        terms, known_terms = [], []
        for i, x in enumerate(raw):
            allowed = known_mask.get(mask(word, i), ())
            known_mass = fsum(q(u, role) for u in allowed)
            fixed_edge = (i == 0 and qflag) or (i == length - 1 and yflag)
            if fixed_edge:
                z = w
            else:
                z = corrected_mass(x, known_mass, known_scale, novel_scale)
                assert z >= w * (1 - 3e-12) and z <= b * (1 + 3e-12)
                z = max(w, z)
            terms.append(z)
            known_terms.append(max(0., known_mass - (w if word in stock else 0.)))
        exact, different = conditional_redraw(w, terms)
        var_mass = different / b
        assert w / b + var_mass <= 1 + 1e-10
        known = fsum(known_terms) / b
        known_redraw = fsum(p / z for p, z in zip(known_terms, terms, strict=True)) / length
        assert 0 <= known <= var_mass + 1e-10 and 0 <= known_redraw <= 1 - exact + 1e-10
        return w / b, var_mass, exact, known, known_redraw, tuple(terms)

    return score, masked, stock, dict(roles=proof, stock_sha256=sha256(encode(sorted(stock))).hexdigest())


def change_site(first, second, audit):
    if shape(first) != shape(second) or first == second:
        return None
    indices = (i for i, (a, b) in enumerate(zip(first, second, strict=True)) if a != b)
    if audit:
        sites = list(indices)
        return sites[0] if len(sites) == 1 else None
    chosen = next(indices)
    return chosen if next(indices, None) is None else None


def allocation(values, n, t):
    observed_exact, observed_union, base_exact, base_union, a, u, mask_exact = values
    if not (1 - u > 1e-10 and 1 - mask_exact > 1e-10):
        return dict(assessable=False, values=values, opportunities=n)
    weight = n / (n + 1)
    raw_active = weight * (observed_union - base_union) / (1 - u)
    active = min(t, max(0., raw_active))
    raw_exact = (weight * (observed_exact - base_exact) - active * (mask_exact - a)) / (1 - mask_exact)
    exact = min(active, max(0., raw_exact))
    predicted_exact = base_exact + active * (mask_exact - a) + exact * (1 - mask_exact)
    predicted_union = base_union + active * (1 - u)
    return dict(assessable=True, values=values, opportunities=n, union=active, exact=exact,
                raw_union=raw_active, raw_exact=raw_exact,
                exact_residual=observed_exact-predicted_exact,
                union_residual=observed_union-predicted_union)


def fit_union(groups, geometry, q, masked, t, audit, budget):
    statistics = []
    for g, n in geometry["groups"].items():
        counts = []
        for row, prior in joint.observations(groups[g]):
            if not prior:
                continue
            w, u, role = row["word"], prior[-1], row["role"]
            same = w == u
            a, v, redraw, _, _, _ = masked(u, role)
            b = q(u, role)[1]
            A = t + (1 - t) * b
            counts.append((int(same), int(same or change_site(u, w, audit) is not None),
                           A * a, A * (a + v), a, a + v, redraw))
        assert len(counts) == n
        statistics.append(tuple(fsum(x[i] for x in counts) / n for i in range(7)))
        budget()
    values = tuple(fsum(row[i] for row in statistics) / len(statistics) for i in range(7))
    return allocation(values, geometry["opportunities"], t)


def forecasts(a, contains, redraw, A, r, active, exact, audit):
    mixtures = ((0., 0.), (r, r), (active, active), (active, 0.), (active, exact))
    if audit:
        return tuple((1 - s / A) * a + ((s - h) / A) * redraw + (h / A) * contains
                     for s, h in mixtures)
    return tuple(((A - s) * a + (s - h) * redraw + h * contains) / A for s, h in mixtures)


def group_record(rows, q, masked, stock, fit, audit, budget):
    t, r = fit["t"], fit["r"]
    union, exact = fit["allocation"]["union"], fit["allocation"]["exact"]
    histories = defaultdict(list)
    tapes = defaultdict(list)
    values, events = defaultdict(list), defaultdict(list)
    geometry = [0, 0, 0, 0]
    identity = sha256()
    neighbors = memory.neighbors(stock, audit)
    for i, row in enumerate(rows):
        w, role = row["word"], row["role"]
        s = shape(w)
        key = row["page"], role
        tape = tapes[key]
        own = ([u for u in tape if shape(u) == s] if audit else histories[key, s])
        n = len(own)
        geometry[min(n, 3)] += 1
        value, b = q(w, role)
        A = t + (1 - t) * b
        same = bool(tape) and shape(tape[-1]) == s
        total_shape = A if same else ((1 - t) * b if tape else b)

        if own:
            u = own[-1]
            a0, v, g0, known, g_known, holes = masked(u, role)
            site = change_site(u, w, audit)
            g = g0 if u == w else (value / (len(u) * holes[site]) if site is not None else 0.)
            probabilities = forecasts(value / b, int(u == w), g, A, r, union, exact, audit)
            assert all(0 < z <= 1 + 1e-12 for z in probabilities)
        else:
            probabilities = (value / b,) * len(MODELS)

        logs = tuple(log2(total_shape * p) for p in probabilities)
        values["FULL"].append(logs)
        if w not in stock:
            values["UNFAMILIAR"].append(logs)
        if n >= 2:
            values["MULTIVISIT"].append(logs)
            events["RECENT"].append((int(u == w), forecasts(a0, 1, g0, A, r, union, exact, audit)))
            events["ANY"].append((int(site is not None), forecasts(v, 0, 1 - g0, A, r, union, exact, audit)))
            events["UNFAMILIAR_VARIANT"].append((int(site is not None and w not in stock), forecasts(
                max(0., v - known), 0, max(0., 1 - g0 - g_known), A, r, union, exact, audit)))
            if u in stock and neighbors(u):
                events["KNOWN"].append((int(site is not None and w in stock), forecasts(
                    known, 0, g_known, A, r, union, exact, audit)))
        if n >= 3 and own[-3] != u:
            older = own[-3]
            older_p = q(older, role)[0]
            diff = change_site(u, older, audit)
            g = older_p / (len(u) * holes[diff]) if diff is not None else 0.
            events["OLDER_NOT_LAST"].append((int(w == older), forecasts(
                older_p / b, 0, g, A, r, union, exact, audit)))
        identity.update(encode([row["locus"], row["i"], role, n, same, w not in stock,
                                sha256(w.encode("ascii")).hexdigest()]))
        if not audit:
            own.append(w)
        tape.append(w)
        if i % 64 == 0:
            budget()
    scores = {k: dict(n=len(values[k]), sum=[fsum(s[j] for s in values[k]) for j in range(len(MODELS))])
              for k in PANELS}
    rates = {k: dict(n=len(events[k]), obs=sum(s[0] for s in events[k]),
                    expected=[fsum(s[1][j] for s in events[k]) for j in range(len(MODELS))]) for k in EVENTS}
    return dict(panels=scores, events=rates, visit_geometry=geometry, identity_sha256=identity.hexdigest())


def score_panel(book, panel, seed, audit):
    groups = {g: row["panels"][panel] for g, row in book.items() if row["panels"][panel]["n"]}
    slots = sum(row["n"] for row in groups.values())
    minimum, group_min = PANELS[panel]
    supported = slots >= minimum and len(groups) >= group_min
    tests = {}
    for i, (name, (a, b)) in enumerate(CONTRASTS.items()):
        effects = {g: (row["sum"][a] - row["sum"][b]) / row["n"] for g, row in groups.items()}
        tests[name] = memory.infer(effects, seed + i, audit, .02) if supported else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=slots, groups=len(groups), passes=supported), tests=tests)





def rate_panel(book, event, seed, audit):
    groups = {g: x["events"][event] for g, x in book.items() if x["events"][event]["n"]}
    n = sum(x["n"] for x in groups.values())
    minimum, n_groups, margin = EVENTS[event]
    assess = n >= minimum and len(groups) >= n_groups
    total = len(groups)
    observed = fsum(x["obs"] / x["n"] for x in groups.values()) / total if total else None
    models = {}
    for j, label in enumerate(MODELS):
        values = {g: (x["obs"] - x["expected"][j]) / x["n"] for g, x in groups.items()}
        test = memory.infer(values, seed + j, audit, margin) if assess else dict(status="UNASSESSABLE")
        estimate = fsum(x["expected"][j] / x["n"] for x in groups.values()) / total if total else None
        models[label] = dict(test=test, estimate=estimate)
    return dict(support=dict(slots=n, groups=total, passes=assess),
                observed=observed, events=sum(x["obs"] for x in groups.values()), models=models)


def verdict(views):
    if any("panels" not in v for v in views.values()):
        return "UNASSESSABLE_CALIBRATION_OR_MASK"
    if any(not v["panels"]["MULTIVISIT"]["support"]["passes"] for v in views.values()):
        return "UNASSESSABLE_MULTIVISIT"
    preferred = []
    for name in ("REDRAW", "COMBINED"):
        keys = [f"{name}_{other}" for other in ("INDEX", "EXACT", "SHAPE")]
        decisive = all(v["panels"]["MULTIVISIT"]["tests"][k]["status"] == "POSITIVE"
                       for v in views.values() for k in keys)
        if decisive:
            adequate = all(r["models"][name]["test"]["status"] == "EQUIVALENT"
                           for v in views.values() for r in v["events"].values())
            complete = all(v["panels"][p]["tests"][f"{name}_INDEX"]["status"] in ("EQUIVALENT", "OPEN", "POSITIVE")
                           for v in views.values() for p in ("FULL", "UNFAMILIAR"))
            preferred.append((name, adequate and complete))
    if not preferred:
        return "OPEN_OR_MIXED"
    if any(ok for _, ok in preferred):
        return "ONE_SIGN_COMPONENT_CONDITIONALLY_ADEQUATE"
    return "ONE_SIGN_COMPONENT_PREDICTIVE_ONLY"


def inspect_fitted_masks(q, masked, rows):
    chosen = sorted({(r["word"], r["role"]) for r in rows},
                    key=lambda p: (p[0].startswith("q"), p[0].endswith("y"), len(p[0]), p))
    stride = max(1, len(chosen) // 8)
    for u, role in chosen[::stride]:
        for i, expected in enumerate(masked(u, role)[-1]):
            v = fsum(q(w, role)[0] for sign in grouped.ALPHABET
                     if shape(w := u[:i] + sign + u[i + 1:]) == shape(u))
            assert abs(expected / v - 1) <= 4e-10


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, source = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    material = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, view in enumerate(VIEWS):
        groups = defaultdict(list)
        rows = material[view]
        assert len(rows) == (5000, 12676)[vi]
        for row in rows:
            groups[row["group"]].append(row)
        supports = {f: calibration_geometry({g: rs for g, rs in groups.items() if folds[g] == (f + 1) % 5})
                    for f in range(5)}
        summary = dict(calibration_support=supports, words=len(rows), groups=len(groups))
        views[view] = summary
        if not all(x["passes"] for x in supports.values()):
            continue
        models, ledger = {}, {}
        for f in range(5):
            cal = (f + 1) % 5
            fit_groups = sorted(g for g in groups if folds[g] not in (cal, f))
            cal_groups = sorted(g for g in groups if folds[g] == cal)
            held = sorted(g for g in groups if folds[g] == f)
            assert fit_groups and cal_groups and held
            training = [x for x in rows if x["group"] in fit_groups]
            q, masked, stock, proof = fitted(training, audit, budget)
            if owned:
                inspect_fitted_masks(q, masked, training)
            fit = previous.calibrate(groups, supports[f], q, budget)
            fit["allocation"] = fit_union(groups, supports[f], q, masked, fit["t"], audit, budget)
            models[str(f)] = dict(train=fit_groups, cal=cal_groups, held=held, train_slots=len(training),
                                  fit=fit, base=proof)
            checkpoint(dict(stage="FIT_SEALED", view=view, fold=f))
            if not fit["allocation"]["assessable"]:
                break
            for g in held:
                ledger[g] = group_record(groups[g], q, masked, stock, fit, audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=g, n=len(groups[g])))
        summary.update(ledger=ledger, fits=models)
        if set(ledger) == set(groups):
            scores = {p: score_panel(ledger, p, 2164000 + 1000 * vi + 100 * j, audit)
                      for j, p in enumerate(PANELS)}
            rates = {k: rate_panel(ledger, k, 2164500 + 1000 * vi + 10 * j, audit)
                     for j, k in enumerate(EVENTS)}
            summary.update(panels=scores, events=rates)
    return dict(outcome=verdict(views), views=views, source_policy_counts=source, protected_access=False)


def qualify():
    previous.qualify()
    selected = allocation((.15, .4, .06, .3, .2, .45, .6), 900, .3)
    assert selected["assessable"] and 0 < selected["exact"] < selected["union"] <= .3
    clipped = allocation((.23, .3, .06, .3, .2, .45, .6), 900, .3)
    assert clipped["exact"] == clipped["union"] == 0
    assert not allocation((.11, .4, .06, .3, .2, .45, 1.), 900, .3)["assessable"]
    assert change_site("abc", "abd", False) == change_site("abc", "abd", True) == 2
    assert change_site("abc", "aby", False) is None
    q = (F(1, 7), F(2, 7), F(4, 7))
    surfaces = ("aba", "abb", "aaa")
    holes = {(i, n): [j for j, other in enumerate(surfaces)
                      if u[:n] + u[n + 1:] == other[:n] + other[n + 1:]]
             for i, u in enumerate(surfaces) for n in range(3)}
    G = [[sum((q[j] / sum(q[k] for k in holes[i, site]) for site in range(3) if j in holes[i, site]), F(0))
          / 3 for j in range(3)] for i in range(3)]
    assert all(sum(row) == 1 for row in G)
    assert all(q[i] * G[i][j] == q[j] * G[j][i] for i, j in product(range(3), repeat=2))
    A, r, active, exact = F(2, 5), F(1, 20), F(2, 15), F(1, 10)
    for i in range(3):
        matrix = [forecasts(q[j], int(i == j), G[i][j], A, r, active, exact, False) for j in range(3)]
        for j, row in enumerate(matrix):
            verification = forecasts(q[j], int(i == j), G[i][j], A, r, active, exact, True)
            assert all(abs(x - y) <= 1e-15 for x, y in zip(row, verification, strict=True))
        assert all(abs(sum(k) - 1) <= 1e-15 for k in zip(*matrix, strict=True))
        union = [j for j, v in enumerate(surfaces) if j == i or change_site(surfaces[i], v, True) is not None]
        measured = [sum(matrix[j][k] for j in union) for k in (2, 3, 4)]
        assert max(measured) - min(measured) <= 1e-15
        assert matrix[i][2] > matrix[i][4] > matrix[i][3]


def owned_records():
    yield from grouped.owned_records()


def verify_producer_receipt(out, freeze, expected_path):
    previous.verify_producer_receipt(out, freeze, expected_path)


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
            for r, split, folds in owned_records():
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(v["panels"]["MULTIVISIT"]["support"]["passes"] and
                   v["events"]["ANY"]["support"]["passes"] for v in result["views"].values())
        assert all(any(f["fit"]["allocation"]["union"] > 0 for f in v["fits"].values())
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["same stationary marginal and exact-or-variant allocation",
                     "exact masked masses checked against explicit grouped Q site enumeration",
                     "pure redraw and exact copy make different held forecasts",
                     "both full invented strict phases with independent all-site sums"]))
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
