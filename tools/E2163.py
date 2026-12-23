"""Compare per-shape page preferences and serial visit memory at common adjacent odds."""
from collections import Counter, defaultdict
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
from tools import E2161 as previous

SOURCE, VIEWS, HARD_SECONDS = previous.SOURCE, previous.VIEWS, previous.HARD_SECONDS
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
grouped, memory = previous.grouped, previous.memory
fitted, calibrate = previous.fitted, previous.calibrate
calibration_geometry, shape = previous.calibration_geometry, previous.shape
OUT = "results/E2163"
REG = "data/metadata/E2163_registration.json"
PROTOCOL = "experiments/E2163_PAGE_VERSUS_VISIT_MEMORY_PROTOCOL.md"
CODE = "tools/E2163.py"
MODELS = ("LOCAL", "INDEX", "PAGE")
CONTRASTS = {"PAGE_INDEX": (2, 1), "PAGE_LOCAL": (2, 0), "INDEX_LOCAL": (1, 0)}
PANELS = {"FULL": (1000, 20), "UNFAMILIAR": (150, 15), "MULTIVISIT": (500, 20)}
EVENTS = {
    "RECENT": (400, 20, F(3, 100)),
    "OLDER_NOT_LAST": (400, 20, F(3, 100)),
    "VARIANT": (400, 20, F(2, 100)),
    "VISIT1": (500, 20, F(3, 100)),
    "VISIT3": (500, 20, F(3, 100)),
}


def conditioned(a, n, latest, number, same, keep, r, audit):
    """Predict any event in the queried shape from its observed history."""
    if n == 0:
        assert not same and number == latest == 0
        return a, a, a
    assert 0 <= latest <= number <= n and 0 <= r < keep
    if audit:
        c = r / keep
        indexed = a + c * (latest - a)
        page_preference = a + c * (number - n * a) / (1 + (n - 1) * c)
    else:
        indexed = ((keep - r) * a + r * latest) / keep
        page_preference = ((keep - r) * a + r * number) / (keep + (n - 1) * r)
    if n == 1:
        assert abs(page_preference - indexed) <= 1e-12
    return indexed if same else a, indexed, page_preference


def anchor_only(a, c, lag, contiguous, audit):
    if audit:
        retained = 1
        for _ in range(lag):
            retained *= c
        p = retained + (1 - retained) * a
        stable = c + (1 - c) * a
    else:
        p = a + c**lag * (1 - a)
        stable = a + c * (1 - a)
    return p if contiguous else a, p, stable


def group_record(rows, q, stock, fit, audit, budget):
    t, r = fit["t"], fit["r"]
    tapes = defaultdict(list)
    recent = defaultdict(list)
    indexed_counts = defaultdict(Counter)
    score = defaultdict(list)
    events = defaultdict(list)
    geometry = [0, 0, 0, 0]
    neighbors = memory.neighbors(stock, audit)
    proof = sha256()

    for i, row in enumerate(rows):
        w, role = row["word"], row["role"]
        stream = (row["page"], role)
        tape = tapes[stream]
        s = shape(w)
        key = (*stream, s)
        if audit:
            own = [(j, v) for j, v in enumerate(tape) if shape(v) == s]
            counts = Counter(v for _, v in own)
        else:
            own, counts = recent[key], indexed_counts[key]
        n = len(own)
        geometry[min(n, 3)] += 1
        same = bool(tape) and shape(tape[-1]) == s
        assert same == (bool(own) and own[-1][0] == len(tape) - 1)
        value, b = q(w, role)
        keep, c = previous.retention(b, t, r)
        shape_p = keep if same else ((1 - t) * b if tape else b)
        latest = own[-1][1] if own else None
        prediction = conditioned(value / b, n, int(w == latest), counts[w], same, keep, r, audit)
        logs = tuple(log2(shape_p * x) for x in prediction)
        score["FULL"].append(logs)
        if w not in stock:
            score["UNFAMILIAR"].append(logs)
        if n >= 2:
            score["MULTIVISIT"].append(logs)
            exact = q(latest, role)[0] / b
            p = conditioned(exact, n, 1, counts[latest], same, keep, r, audit)
            events["RECENT"].append((int(w == latest), p))
            if latest in stock:
                variants = neighbors(latest)
                if variants:
                    v = fsum(q(x, role)[0] for x in variants) / b
                    p = conditioned(v, n, 0, sum(counts[x] for x in variants), same, keep, r, audit)
                    events["VARIANT"].append((int(w in variants), p))
        if n >= 3:
            older = own[-3][1]
            if older != latest:
                a = q(older, role)[0] / b
                p = conditioned(a, n, 0, counts[older], same, keep, r, audit)
                events["OLDER_NOT_LAST"].append((int(w == older), p))
            for distance in (1, 3):
                pos, anchor = own[-distance]
                a = q(anchor, role)[0] / b
                uninterrupted = (len(tape) - pos) == distance
                p = anchor_only(a, c, distance, uninterrupted, audit)
                if distance == 1:
                    assert abs(p[1] - p[2]) <= 1e-12
                events[f"VISIT{distance}"].append((int(w == anchor), p))

        if i % 128 == 0:
            budget()
        proof.update(encode([row["locus"], row["i"], role, len(tape), n, same, w not in stock,
                             sha256(w.encode("ascii")).hexdigest()]))
        if not audit:
            own.append((len(tape), w))
            counts[w] += 1
        tape.append(w)

    assert [sum(geometry), sum(geometry[2:]), geometry[3]] == [
        len(score["FULL"]), len(score["MULTIVISIT"]), len(events["VISIT3"])]
    panels = {k: dict(n=len(score[k]), sum=[fsum(x[j] for x in score[k]) for j in range(len(MODELS))])
              for k in PANELS}
    rates = {k: dict(n=len(events[k]), obs=sum(x[0] for x in events[k]),
                     expected=[fsum(x[1][j] for x in events[k]) for j in range(len(MODELS))])
             for k in EVENTS}
    return dict(panels=panels, events=rates, visit_geometry=geometry, identity_sha256=proof.hexdigest())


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


def verdict(views):
    primary = [v["panels"]["MULTIVISIT"]["tests"] for v in views.values()]
    if any(o["status"] == "UNASSESSABLE" for r in primary for o in r.values()):
        return "UNASSESSABLE_PRIMARY"
    for winner, condition, comparison in (("PAGE", "POSITIVE", "PAGE_LOCAL"),
                                          ("INDEX", "NEGATIVE", "INDEX_LOCAL")):
        decisive = all(r["PAGE_INDEX"]["status"] == condition and r[comparison]["status"] == "POSITIVE"
                       for r in primary)
        if decisive:
            no_loss = all(v["panels"][p]["tests"][comparison]["status"] in ("EQUIVALENT", "OPEN", "POSITIVE")
                          for v in views.values() for p in ("FULL", "UNFAMILIAR"))
            adequate = all(r["models"][winner]["test"]["status"] == "EQUIVALENT"
                           for v in views.values() for r in v["events"].values())
            return winner + ("_CONDITIONALLY_ADEQUATE" if no_loss and adequate else "_PREDICTIVE_ONLY")
    return "OPEN_OR_MIXED"


def qualify():
    previous.qualify()
    q = (F(1, 5), F(2, 5), F(2, 5))
    A, r = F(7, 20), F(1, 10)
    c = r / A
    for history in ((), (0,), (1,), (0, 1), (1, 0), (0, 0, 1), (2, 1, 2, 2)):
        n = len(history)
        for same in ({False, True} if history else {False}):
            rows = []
            for j, a in enumerate(q):
                latest = int(bool(history) and history[-1] == j)
                v = conditioned(a, n, latest, history.count(j), same, A, r, False)
                assert v == conditioned(a, n, latest, history.count(j), same, A, r, True)
                rows.append(v)
            assert tuple(map(sum, zip(*rows, strict=True))) == (1, 1, 1)
            if len(history) == 1:
                assert all(v[1] == v[2] for v in rows)
    left = conditioned(q[0], 2, 1, 1, False, A, r, False)
    right = conditioned(q[0], 2, 0, 1, False, A, r, False)
    assert left[0] == right[0] and left[1] > left[2] == right[2] > right[1]
    for a, contiguous in product(q, (False, True)):
        first, third = (anchor_only(a, c, d, contiguous, False) for d in (1, 3))
        assert first == anchor_only(a, c, 1, contiguous, True)
        assert third == anchor_only(a, c, 3, contiguous, True)
        assert first[1] == first[2] == third[2] > third[1]
    for i, j in product(range(3), repeat=2):
        v = conditioned(q[j], 1, int(i == j), int(i == j), False, A, r, False)
        assert q[i] * v[2] == q[i] * v[1]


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
        cards={p:score_panel(book,p,2163000+1000*vi+100*j,audit) for j,p in enumerate(PANELS)}
        rates={k:rate_panel(book,k,2163500+1000*vi+10*j,audit) for j,k in enumerate(EVENTS)}
        views[v]=dict(**summary,ledger=book,fits=models,panels=cards,events=rates)
    result=verdict(views) if available else "UNASSESSABLE_CALIBRATION"
    return dict(outcome=result,views=views,source_policy_counts=source,protected_access=False)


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
                   v["events"]["VISIT3"]["support"]["passes"] for v in result["views"].values())
        assert all(abs(
                   v["events"]["VISIT1"]["models"]["INDEX"]["estimate"] -
                   v["events"]["VISIT1"]["models"]["PAGE"]["estimate"]) < 1e-12
                   for v in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["full finite conditional normalization and common adjacent pair law",
                     "fixed count with exchanged prior order separates serial and page predictions",
                     "exact anchor-only lag-one agreement and lag-three separation",
                     "both full invented strict phases and geometry supports"]))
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
