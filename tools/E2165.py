"""Compare page and local shape continuity at the same adjacent word law."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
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
from tools.E2165_shape_memory import StableAndLocal, anchor_path, calibrate_decay, histories

SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
grouped, memory = previous.grouped, previous.memory
OUT = "results/E2165"
REG = "data/metadata/E2165_registration.json"
PROTOCOL = "experiments/E2165_STABLE_LOCAL_SHAPE_PROTOCOL.md"
CODE = "tools/E2165.py"
MODELS = ("LOCAL", "PAGE", "BOTH")
CONTRASTS = {"PAGE_LOCAL": (1, 0), "BOTH_LOCAL": (2, 0), "BOTH_PAGE": (2, 1)}
PANELS = {"FULL": (1000, 20), "UNFAMILIAR": (150, 15), "LONG_HISTORY": (500, 20)}
EVENTS = {
    "SHAPE1": (500, 20, F(2, 100)),
    "SHAPE3": (500, 20, F(2, 100)),
    "SHAPE5": (500, 20, F(2, 100)),
    "EXACT1": (500, 20, F(5, 1000)),
    "EXACT3": (500, 20, F(5, 1000)),
    "EXACT5": (500, 20, F(5, 1000)),
    "DISTINCT5": (500, 20, F(1, 100)),
    "KNOWN_VARIANT": (500, 20, F(2, 100)),
}
REFERENCE = {
    "LOCAL": (("PAGE_LOCAL", "NEGATIVE"), ("BOTH_LOCAL", "NEGATIVE")),
    "PAGE": (("PAGE_LOCAL", "POSITIVE"), ("BOTH_PAGE", "NEGATIVE")),
    "BOTH": (("BOTH_LOCAL", "POSITIVE"), ("BOTH_PAGE", "POSITIVE")),
}


def third_geometry(groups):
    result = {}
    for group, tape in groups.items():
        lengths = Counter((r["page"], r["role"]) for r in tape)
        n = sum(max(0, width - 3) for width in lengths.values())
        if n:
            result[group] = n
    total = sum(result.values())
    return dict(opportunities=total, groups=result, passes=total >= 300 and len(result) >= 6)


def third_fit(groups, geometry, q, t, budget):
    found, baselines = [], []
    for g, n in geometry["groups"].items():
        outcomes, bases = [], []
        for row, tape in joint.observations(groups[g]):
            if len(tape) == 3:
                u = tape[0]
                outcomes.append(int(joint.shape(row["word"]) == joint.shape(u)))
                bases.append(q(u, row["role"])[1])
        assert len(outcomes) == len(bases) == n
        found.append(sum(outcomes) / n)
        baselines.append(fsum(bases) / n)
        budget()
    return calibrate_decay(t, fsum(baselines)/len(found), fsum(found)/len(found), geometry["opportunities"])


def setup_models(fit, law, audit):
    t = fit["t"]
    bend = fit["decay"]
    params = ((t, 0.), (0., t), (bend["local"], bend["stable"]))
    engines = {}
    for role, shapes in law["shapes"].items():
        B = {(n, q, y): prob for n, q, y, prob in shapes}
        B[(joint.CAP + 1, False, False)] = law["overflow"][role]
        assert abs(fsum(B.values())-1.) < 1e-10
        engines[role] = tuple(StableAndLocal(B, s, d, audit) for s, d in params)
    return params, engines


def group_record(rows, q, stock, fit, engines, anchored, audit, budget):
    t, r = fit["t"], fit["r"]
    values, events = defaultdict(list), defaultdict(list)
    histories_by_role = defaultdict(lambda: ([], Counter(), Counter(), {}))
    neighbors = memory.neighbors(stock, audit)
    identities = sha256()
    for i, row in enumerate(rows):
        w, role = row["word"], row["role"]
        shape = joint.shape(w)
        tape, forced, duplicates, latest = histories_by_role[row["page"], role]
        if audit:
            forced, duplicates, last = histories([joint.shape(u) for u in tape])
            donor = next((u for u in reversed(tape) if joint.shape(u) == shape), None)
            seen = forced[shape] + duplicates[shape]
        else:
            last = joint.shape(tape[-1]) if tape else None
            donor = latest.get(shape)
            seen = forced[shape] + duplicates[shape]
        word_mass, B = q(w, role)
        assert all(engine.masses[shape] == B for engine in engines[role])
        c = r / (t + (1 - t) * B)
        a = word_mass / B
        spelling = (1 - c) * a + c * int(w == donor) if donor is not None else a
        shapes = tuple(x.probability(shape, last, forced, duplicates) for x in engines[role])
        if len(tape) <= 1:
            assert max(shapes) - min(shapes) < 1e-12
        assert 0. < spelling <= 1. + 1e-12 and all(0. < p <= 1. + 1e-12 for p in shapes)
        scores = tuple(log2(s * spelling) for s in shapes)
        values["FULL"].append(scores)
        if w not in stock:
            values["UNFAMILIAR"].append(scores)
        if len(tape) >= 5:
            values["LONG_HISTORY"].append(scores)
            for lag in (1, 3, 5):
                u = tape[-lag]
                anchor_shape = joint.shape(u)
                base_mass, shape_mass = q(u, role)
                conditional_exact = base_mass / shape_mass
                shared, retained = anchored(anchor_shape, role, lag)
                exact = tuple(conditional_exact * s + (1 - conditional_exact) * n
                              for s, n in zip(shared, retained, strict=True))
                hits = int(shape == anchor_shape), int(w == u)
                events[f"SHAPE{lag}"].append((hits[0], shared))
                events[f"EXACT{lag}"].append((hits[1], exact))
                if lag == 5:
                    events["DISTINCT5"].append((hits[0] - hits[1],
                                                tuple(a - b for a, b in zip(shared, exact, strict=True))))
        if seen >= 2 and donor in stock:
            family = neighbors(donor)
            if family:
                known = (1 - c) * fsum(q(v, role)[0] for v in family) / B
                events["KNOWN_VARIANT"].append((int(w in family), (known,) * len(MODELS)))
        identities.update(encode([row["locus"], row["i"], role, len(tape), seen,
                                  w not in stock, sha256(w.encode("ascii")).hexdigest()]))
        if not audit:
            (duplicates if last == shape else forced)[shape] += 1
            latest[shape] = w
        tape.append(w)
        if i % 32 == 0:
            budget()
    panels = {k: dict(n=len(values[k]), sum=[fsum(row[j] for row in values[k]) for j in range(len(MODELS))])
              for k in PANELS}
    rates = {k: dict(n=len(events[k]), obs=sum(x[0] for x in events[k]),
                     expected=[fsum(x[1][j] for x in events[k]) for j in range(len(MODELS))]) for k in EVENTS}
    return dict(panels=panels, events=rates, identity_sha256=identities.hexdigest())


def fit_anchor(params, engines, fit, audit):
    @lru_cache(maxsize=4608)
    def anchored(shape, role, lag):
        B = engines[role][0].masses[shape]
        t, r = fit["t"], fit["r"]
        c = r / (t + (1 - t) * B)
        step = [anchor_path(B, local, stable, c, lag, audit) for local, stable in params]
        shape_prob, spell = tuple(zip(*step, strict=True))
        for p, n, (local, stable) in zip(shape_prob, spell, params, strict=True):
            analytic = B + (1 - B) * (stable + (1 - stable) * local**lag)
            assert abs(p - analytic) < 1e-12 and 0 <= n <= p + 1e-12
        if lag == 1:
            assert max(shape_prob)-min(shape_prob) < 1e-12
            assert all(abs(x-r)<1e-12 for x in spell)
        return shape_prob, spell

    return anchored


def verdict(views):
    if any("panels" not in v for v in views.values()):
        return "UNASSESSABLE_CALIBRATION"
    if any(not v["panels"][p]["support"]["passes"] for v in views.values() for p in ("FULL","LONG_HISTORY")):
        return "UNASSESSABLE_PRIMARY"
    for name, comparisons in REFERENCE.items():
        wins = all(v["panels"][p]["tests"][k]["status"] == s
                   for v in views.values() for p in ("FULL","LONG_HISTORY") for k,s in comparisons)
        if not wins:
            continue
        unfamiliar = all(v["panels"]["UNFAMILIAR"]["tests"][k]["status"] not in (
            "UNASSESSABLE","NEGATIVE" if s=="POSITIVE" else "POSITIVE")
                         for v in views.values() for k,s in comparisons)
        shape_ok = all(v["events"][k]["models"][name]["test"]["status"] == "EQUIVALENT"
                       for v in views.values() for k in ("SHAPE1","SHAPE3","SHAPE5"))
        if not (unfamiliar and shape_ok):
            return name + "_PREDICTIVE_ONLY"
        all_ok = all(x["models"][name]["test"]["status"]=="EQUIVALENT"
                     for v in views.values() for x in v["events"].values())
        return name + ("_JOINT_ADEQUATE" if all_ok else "_SHAPE_ADEQUATE_SPELLING_OPEN")
    return "OPEN_OR_MIXED"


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





def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, source_policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    material = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = material[v]
        assert len(rows) == (5000, 12676)[vi]
        groups = defaultdict(list)
        for row in rows:
            groups[row["group"]].append(row)
        windows = {}
        for held in range(5):
            cal = (held + 1) % 5
            band = {g: rs for g, rs in groups.items() if folds[g] == cal}
            windows[held] = dict(adjacent=joint.calibration_geometry(band), third=third_geometry(band))
        view = dict(words=len(rows), groups=len(groups), calibration_support=windows)
        views[v] = view
        if not all(a["passes"] for w in windows.values() for a in w.values()):
            continue
        ledger, fits = {}, {}
        for f in range(5):
            cal = (f + 1) % 5
            a = sorted(g for g in groups if folds[g] not in (f, cal))
            b = sorted(g for g in groups if folds[g] == cal)
            c = sorted(g for g in groups if folds[g] == f)
            assert a and b and c
            training = [row for row in rows if row["group"] in a]
            q, stock, law = joint.fitted(training, audit, budget)
            fit = joint.calibrate(groups, windows[f]["adjacent"], q, budget)
            fit["decay"] = third_fit(groups, windows[f]["third"], q, fit["t"], budget)
            params, models = setup_models(fit, law, audit)
            anchored = fit_anchor(params, models, fit, audit)
            fits[str(f)] = dict(train=a, cal=b, held=c, train_slots=len(training), fit=fit, base=law)
            checkpoint(dict(stage="FIT_SEALED", view=v, fold=f))
            for g in c:
                ledger[g] = group_record(groups[g], q, stock, fit, models, anchored, audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, n=len(groups[g])))
            anchored.cache_clear()
            StableAndLocal.coefficients.cache_clear()
        assert set(ledger) == set(groups)
        scores = {p: score_panel(ledger, p, 2165000 + 1000 * vi + 100 * j, audit)
                  for j, p in enumerate(PANELS)}
        rates = {k: rate_panel(ledger, k, 2165500 + 1000 * vi + 10 * j, audit)
                 for j, k in enumerate(EVENTS)}
        view.update(ledger=ledger, fits=fits, panels=scores, events=rates)
    return dict(outcome=verdict(views), views=views, source_policy_counts=source_policy,
                protected_access=False)


def qualify():
    from tools.E2165_shape_memory import qualify_shape_memory
    joint.qualify()
    assert qualify_shape_memory()["status"] == "CORE_PASS"
    assert not third_geometry({})["passes"]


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



def mixed_owned_records():
    from random import Random
    from tools import E2159

    rng = Random(21650613)
    letters = "abcdhloprst"
    literal = dict(zip("abcdefghijklmnopqrstuvwxyz",
                       ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    widths = tuple(range(3, 9))
    common = {n: ["".join(rng.choices(letters, k=n)) for _ in range(16)] for n in widths}
    for n, stock in common.items():
        for j in range(4):
            run = 1 + j % min(3, n - 2)
            stock[j] = stock[j][0] + "i" * run + stock[j][1 + run:]
    parameters = {}
    last = {}
    role_for = E2159.whole.prior.prefix.role

    for row, split, folds in owned_records():
        tokens, units, spans = (row[k].copy() for k in ("tokens", "units", "spans"))
        page = row["locus_id"].rsplit(".", 1)[0]
        for i in range(1, len(tokens)):
            key = row["view"], page, role_for(i, len(tokens))
            if key not in parameters:
                a, b = rng.sample(widths, 2)
                parameters[key] = [7 if n == a else 4 if n == b else 1 for n in widths]
            if key in last and rng.random() < .18:
                n = last[key]
            else:
                n = rng.choices(widths, weights=parameters[key])[0]
            last[key] = n
            word = ("".join(rng.choices(letters, k=n)) if rng.random() < .34 else rng.choice(common[n]))
            tokens[i] = word
            units[i] = [literal[c] for c in word]
            spans[i] = [dict(start=j,end=j+1,code=u,rule_line=1) for j,u in enumerate(units[i])]
        yield row | dict(tokens=tokens, units=units, spans=spans), split, folds


def owned(mixed=False):
    out = OUT + "/owned/" + str(time.time_ns())
    base.write(out + "/started.json", dict(source_payload_reads=0, fixture="mixed" if mixed else "endpoint"))
    try:
        qualify()
        p = out + "/invented.jsonl.gz"
        with gzip.open(ROOT / p, "xb") as f:
            for r, split, folds in (mixed_owned_records() if mixed else owned_records()):
                f.write(encode(r))
        digest = base.sha(p)
        run_once(p, digest, split, folds, out, False, "0" * 40, True)
        verify_producer_receipt(out, "0" * 40, p)
        receipt = run_once(p, digest, split, folds, out, True, "0" * 40, True)
        assert receipt["status"] == "AUDIT_PASS"
        result = base.readgz(out + "/producer.json.gz")
        assert all(all(p["support"]["passes"] for p in v["panels"].values()) and
                   all(v["events"][k]["support"]["passes"] for k in ("SHAPE1","SHAPE3","SHAPE5"))
                   for v in result["views"].values())
        if mixed:
            assert all(any(z["fit"]["decay"]["local"] > 0 and z["fit"]["decay"]["stable"] > 0
                           for z in v["fits"].values()) for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact common adjacent paired word law and independent Dirichlet integration",
                     "held five-step shape and full word predictions",
                     "independent binary path and causal history operations",
                     "both complete invented phases with support and exact audit"]))
    print(out + "/qualification.json")


def main():
    if sys.argv[1:] in (["--owned"], ["--owned-mixed"]):
        owned(mixed=sys.argv[1] == "--owned-mixed")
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
