"""Test the fate of a known spelling after an intervening different shape."""
from collections import defaultdict
from fractions import Fraction as F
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
from tools import E2160 as joint

SOURCE, VIEWS, HARD_SECONDS = joint.SOURCE, joint.VIEWS, joint.HARD_SECONDS
base, page, encode, markers = joint.base, joint.page, joint.encode, joint.markers
grouped, memory = joint.grouped, joint.memory
fitted, calibrate = joint.fitted, joint.calibrate
calibration_geometry = joint.calibration_geometry
shape = joint.shape
OUT = "results/E2161"
REG = "data/metadata/E2161_registration.json"
PROTOCOL = "experiments/E2161_INTERRUPTED_SHAPE_RECALL_PROTOCOL.md"
CODE = "tools/E2161.py"
MODELS = ("LOCAL", "INDEX")
PANELS = {"FULL": (1000, 20), "UNFAMILIAR": (150, 15), "RETURN": (400, 20)}
EVENTS = {
    "RETURN": (400, 20, F(3, 100)),
    "RETURN2": (150, 15, F(3, 100)),
    "VARIANT": (150, 15, F(2, 100)),
    "EXACT1": (500, 20, F(5, 1000)),
    "EXACT3": (500, 20, F(5, 1000)),
}


def retention(b, t, r):
    p = t + (1 - t) * b
    assert 0 < p < 1 and 0 <= r < p
    return p, r / p


def exact_at_three(b, a, t, r, audit):
    p, c = retention(b, t, r)
    if audit:
        # Directly enumerate binary shape histories after the given anchor.
        path_mass = {(True, True): p, (True, False): (1 - t) * (1 - b),
                     (False, True): (1 - t) * b, (False, False): t + (1 - t) * (1 - b)}
        local = indexed = 0
        for first, second in product((False, True), repeat=2):
            path = (True, first, second, True)
            probability = path_mass[path[0:2]] * path_mass[path[1:3]] * path_mass[path[2:4]]
            if first and second:
                local += probability * (a + (1 - a) * c**3)
            else:
                local += probability * a
            indexed += probability * (a + (1 - a) * c**sum(path[1:]))
        return local, indexed
    outside = (1 - t)**2 * b * (1 - b)
    retain = r**3 + outside * (c * (1 - (1 - t) * b) + 2 * c**2 * p)
    draw = a * (t**3 + (1 - t**3) * b)
    return draw + (1 - a) * r**3, draw + (1 - a) * retain


def emitted(word, prior, recent, q, role, t, r, audit):
    value, b = q(word, role)
    current = shape(word)
    same = bool(prior) and shape(prior[-1]) == current
    one = prior[-1] if same else None
    remembered = recent[1] if recent else None
    if not prior:
        return value, value
    keep, c = retention(b, t, r)
    shape_prob = keep if same else (1 - t) * b
    a = value / b
    if audit:
        local = joint.event_probability(value, a if same else 0, int(word == one), t, r, 1, True)
        indexed = shape_prob * a if remembered is None else (
            shape_prob * a + shape_prob * c * (int(word == remembered) - a))
    else:
        local = shape_prob * (a if one is None else ((1 - c) * a + c * int(word == one)))
        indexed = shape_prob * (a if remembered is None else ((1 - c) * a + c * int(word == remembered)))
    assert 0 < local <= 1 and 0 < indexed <= 1
    if one == remembered:
        assert abs(local - indexed) <= 1e-12
    return local, indexed


def group_record(rows, q, stock, fit, audit, budget):
    t, r = fit["t"], fit["r"]
    tapes = defaultdict(list)
    lookup = defaultdict(dict)
    scores = defaultdict(list)
    events = defaultdict(list)
    gaps = defaultdict(int)
    ident = sha256()
    neighbors = memory.neighbors(stock, audit)
    for i, row in enumerate(rows):
        w, role = row["word"], row["role"]
        stream = (row["page"], role)
        prior = tapes[stream]
        k = shape(w)
        if audit:
            recent = next(((j, prior[j]) for j in range(len(prior) - 1, -1, -1) if shape(prior[j]) == k), None)
        else:
            recent = lookup[stream].get(k)
        gap = len(prior) - recent[0] if recent else None
        if gap is not None:
            assert gap >= 1 and (gap == 1) == (shape(prior[-1]) == k)
        logs = tuple(log2(x) for x in emitted(w, prior, recent, q, role, t, r, audit))
        scores["FULL"].append(logs)
        if w not in stock:
            scores["UNFAMILIAR"].append(logs)
        if gap is not None and gap > 1:
            gaps[gap] += 1
            u = recent[1]
            mass, b = q(u, role)
            _, c = retention(b, t, r)
            a = mass / b
            h = (int(w == u), (a, a + c * (1 - a)))
            scores["RETURN"].append(logs)
            events["RETURN"].append(h)
            if gap == 2:
                events["RETURN2"].append(h)
            if u in stock:
                candidates = neighbors(u)
                if candidates:
                    v = fsum(q(x, role)[0] for x in candidates) / b
                    assert 0 < v <= 1 - a + 1e-12
                    events["VARIANT"].append((int(w in candidates), (v, v * (1 - c))))
        if len(prior) >= 3:
            for d in (1, 3):
                u = prior[-d]
                mass, b = q(u, role)
                a = mass / b
                if d == 1:
                    p = joint.event_probability(mass, a, 1, t, r, 1, audit)
                    probabilities = (p, p)
                else:
                    probabilities = exact_at_three(b, a, t, r, audit)
                    assert probabilities[1] + 1e-12 >= probabilities[0]
                    ref = joint.event_probability(mass, a, 1, t, r, 3, audit)
                    assert abs(probabilities[0] - ref) <= 1e-12
                events[f"EXACT{d}"].append((int(w == u), probabilities))
        ident.update(encode([row["locus"], row["i"], role, len(prior), gap, w not in stock,
                             sha256(w.encode("ascii")).hexdigest()]))
        if not audit:
            lookup[stream][k] = (len(prior), w)
        prior.append(w)
        if i % 128 == 0:
            budget()
    sums = {name: dict(n=len(scores[name]), sum=[fsum(x[j] for x in scores[name]) for j in range(2)])
            for name in PANELS}
    rates = {name: dict(n=len(events[name]), obs=sum(x[0] for x in events[name]),
                         expected=[fsum(x[1][j] for x in events[name]) for j in range(2)])
             for name in EVENTS}
    return dict(panels=sums, events=rates, return_gaps=dict(sorted(gaps.items())),
                identity_sha256=ident.hexdigest())


def score_panel(book, panel, seed, audit):
    groups = {g: x["panels"][panel] for g, x in book.items() if x["panels"][panel]["n"]}
    n = sum(x["n"] for x in groups.values())
    minimum, n_groups = PANELS[panel]
    assess = n >= minimum and len(groups) >= n_groups
    values = {g: (x["sum"][1] - x["sum"][0]) / x["n"] for g, x in groups.items()}
    test = memory.infer(values, seed, audit, .02) if assess else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n, groups=len(groups), passes=assess), test=test)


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
    scores = [x["panels"]["RETURN"]["test"]["status"] for x in views.values()]
    local = [x["events"]["RETURN"]["models"]["LOCAL"]["test"]["status"] for x in views.values()]
    indexed = [x["events"]["RETURN"]["models"]["INDEX"]["test"]["status"] for x in views.values()]
    if "UNASSESSABLE" in scores + local + indexed:
        return "UNASSESSABLE"
    if all(x == "POSITIVE" for x in local):
        if all(x == "POSITIVE" for x in scores) and all(x == "EQUIVALENT" for x in indexed):
            return "RETURN_RECALL_SUPPORTED"
        return "LOCAL_SHORTFALL_INDEX_UNRESOLVED"
    return "RETURN_COMPARISON_OPEN_OR_MIXED"


def qualify():
    joint.qualify()
    for b, a in product((F(1, 20), F(3, 5)), (F(1, 10), F(2, 3))):
        for t, r in ((F(0), F(0)), (F(3, 10), F(2, 25)), (F(2, 5), F(2, 5))):
            p, c = retention(b, t, r)
            w = b * a
            assert p * (a + c * (1 - a)) == joint.event_probability(w, a, 1, t, r, 1, False)
            result = exact_at_three(b, a, t, r, False)
            assert result == exact_at_three(b, a, t, r, True)
            assert result[0] == joint.event_probability(w, a, 1, t, r, 3, False)
            assert (result[1] > result[0]) == (r > 0)
    q = {"aa": F(1, 5), "bb": F(2, 5), "ccc": F(2, 5)}
    t, r = F(3, 10), F(1, 10)
    def lookup(w, _):
        return q[w], sum(p for word, p in q.items() if shape(word) == shape(w))
    for prior in ([], ["aa"], ["ccc"], ["aa", "ccc"], ["bb", "ccc", "aa"]):
        cells = []
        for w in q:
            recent = next(((j, x) for j, x in reversed(list(enumerate(prior))) if shape(x) == shape(w)), None)
            p = emitted(w, prior, recent, lookup, "role", t, r, False)
            assert p == emitted(w, prior, recent, lookup, "role", t, r, True)
            cells.append(p)
        assert tuple(map(sum, zip(*cells, strict=True))) == (1, 1)
        if prior == ["aa", "ccc"]:
            assert cells[0][1] > cells[0][0] and cells[1][1] < cells[1][0]
            assert cells[0][0] + cells[1][0] == cells[0][1] + cells[1][1]
    if any(EVENTS["RETURN"][i] != PANELS["RETURN"][i] for i in range(2)):
        raise AssertionError("Primary score and rate eligibility must be identical")


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,source=markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    material=grouped.input_rows(raw,entries,audit,budget)
    rosters={}
    for vi,v in enumerate(VIEWS):
        groups=defaultdict(list)
        rows=material[v]
        assert len(rows)==(5000,12676)[vi]
        for r in rows:
            groups[r["group"]].append(r)
        supports={f:calibration_geometry({g:rs for g,rs in groups.items() if folds[g]==(f+1)%5})
                  for f in range(5)}
        rosters[v]=groups,supports
    available=all(x["passes"] for _,s in rosters.values() for x in s.values())
    views={}
    for vi,v in enumerate(VIEWS):
        groups,supports=rosters[v]
        summary=dict(calibration_support=supports,words=len(material[v]),groups=len(groups))
        if not available:
            views[v]=summary
            continue
        book,models={},{}
        for fold in range(5):
            cal=(fold+1)%5
            a={g for g in groups if folds[g] not in (cal,fold)}
            b={g for g in groups if folds[g]==cal}
            c={g for g in groups if folds[g]==fold}
            assert a and b and c and len(a|b|c)==len(a)+len(b)+len(c)==len(groups)
            train=[r for r in material[v] if r["group"] in a]
            q,stock,proof=fitted(train,audit,budget)
            estimates=calibrate(groups,supports[fold],q,budget)
            models[str(fold)]=dict(train=sorted(a),cal=sorted(b),held=sorted(c),
                train_slots=len(train),fit=estimates,base=proof)
            checkpoint(dict(stage="FIT_SEALED",view=v,fold=fold))
            for g in sorted(c):
                book[g]=group_record(groups[g],q,stock,estimates,audit,budget)
                checkpoint(dict(stage="GROUP_COMPLETE",view=v,group=g,n=len(groups[g])))
        assert set(book)==set(groups)
        cards={p:score_panel(book,p,2161000+1000*vi+10*j,audit) for j,p in enumerate(PANELS)}
        rates={k:rate_panel(book,k,2161500+1000*vi+10*j,audit) for j,k in enumerate(EVENTS)}
        views[v]=dict(**summary,ledger=book,fits=models,panels=cards,events=rates)
    result=verdict(views) if available else "UNASSESSABLE_CALIBRATION"
    return dict(outcome=result,views=views,source_policy_counts=source,protected_access=False)


def owned_records():
    yield from grouped.owned_records()


def verify_producer_receipt(out, freeze, expected_path):
    joint.verify_producer_receipt(out, freeze, expected_path)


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
        assert result["outcome"] != "UNASSESSABLE_CALIBRATION"
        assert all(all(f["fit"]["geometry"]["passes"] for f in v["fits"].values())
                   for v in result["views"].values())
        assert all(v["panels"]["FULL"]["support"]["passes"] and v["panels"]["UNFAMILIAR"]["support"]["passes"] and v["panels"]["RETURN"]["support"]["passes"]
                   for v in result["views"].values())
        assert all(v["events"]["RETURN"]["models"]["INDEX"]["estimate"] >
                   v["events"]["RETURN"]["models"]["LOCAL"]["estimate"] for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["exact shared adjacent pair law, conditional normalization, and independent binary path enumeration",
                     "planted interrupted return gives opposite forecast shifts for the anchor and its unrelated alternative", "three fit, one calibration and one held fold per view",
                     "both full invented strict paths with eligible actual-shape revisits"]))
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
