"""Test whether the word's opening predicts its ending beyond three recent signs."""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, groupby
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2142 as previous

grouped, memory = previous.grouped, previous.memory
base, page, encode, markers = previous.base, previous.page, previous.encode, previous.markers
SOURCE, VIEWS = previous.SOURCE, previous.VIEWS
HARD_SECONDS = previous.HARD_SECONDS
OUT = "results/E2144"
REG = "data/metadata/E2144_registration.json"
PROTOCOL = "experiments/E2144_OPENING_INFORMATION_AT_FIXED_END_CONTEXT_PROTOCOL.md"
CODE = "tools/E2144.py"
ALPHABET = tuple(grouped.ALPHABET)
SMOOTH = 20
MIN_WIDTH = 5
PANELS = {"FULL": (120, 18), "SAME_THREE": (80, 15), "STOCK_MATCHED": (100, 15),
          "MARKER_MATCHED": (100, 15), "ALL_UNFAMILIAR": (60, 12)}
MODELS = ("TWO", "THREE", "OPENING", "THREE_PLUS_OPENING", "FAIR")
CONTRASTS = {
    "ADDED_OPENING_OVER_THREE": (3, 1),
    "ADDED_OPENING_OVER_FAIR": (3, 4),
    "THREE_OVER_FAIR": (1, 4),
    "OPENING_OVER_THREE": (2, 1),
    "OPENING_OVER_FAIR": (2, 4),
    "ADDED_OPENING_OVER_OPENING": (3, 2),
}


def predictors(word, role):
    position = (role, len(word))
    base_context = (*position, word[-3:-1])
    third, opening = word[-4], word[0]
    return position, base_context, (*base_context, third), (*base_context, opening), (
        *base_context, third, opening)


def fit_rows(rows, audit, budget):
    rows = [r for r in rows if len(r["word"]) >= MIN_WIDTH]
    fit = tuple((predictors(r["word"], r["role"]), r["word"][-1]) for r in rows)
    totals = Counter(end for _, end in fit)
    alpha = frozenset(ALPHABET)
    assert totals and set(totals) <= alpha
    if audit:
        counts = []
        for i in range(5):
            subset = sorted((key[i], y) for key, y in fit)
            counts.append({k: Counter(y for _, y in part) for k, part in groupby(subset, key=lambda r: r[0])})
            budget()
    else:
        counts = [defaultdict(Counter) for _ in range(5)]
        for x, y in fit:
            for cells, key in zip(counts, x, strict=True):
                cells[key][y] += 1
            budget()

    sample_sizes = [{k: c.total() for k, c in rows.items()} for rows in counts]
    assert all(sum(c.values()) == len(fit) for c in sample_sizes)

    @lru_cache(maxsize=50000)
    def forecast(keys, y):
        common = (totals[y] + Fraction(1, len(ALPHABET))) / (totals.total()+1)
        masses = []
        for index, (layer, key) in enumerate(zip(counts, keys, strict=True)):
            prior = common if index == 0 else masses[0] if index == 1 else masses[1]
            if index == 4:
                prior = (masses[2]+masses[3])/2
            count = layer.get(key)
            n, k = (0, 0) if count is None else (sample_sizes[index][key], count[y])
            masses.append((k + SMOOTH*prior)/(n + SMOOTH))
        assert all(0 < m <= 1 for m in masses)
        return tuple(masses[1:])

    snap = [[(key, sorted(c.items())) for key, c in sorted(layer.items())] for layer in counts]
    return forecast, dict(train_eligible=len(rows), context_counts=list(map(len, counts)),
                          count_sha256=sha256(encode(snap)).hexdigest())


def record_identity(r):
    return r["locus"], r["i"]


def focal_cell(r):
    w = r["word"]
    return r["page"], r["role"], len(w), w[-3:-1]


def same_cell_pairs(records, audit, budget):
    cells = defaultdict(list)
    counts = Counter(wide=0, short=0, opportunities=0, same_opening=0, same_ending=0, eligible=0)
    for row in records:
        if len(row["word"]) < MIN_WIDTH:
            counts["short"] += 1
            continue
        cells[focal_cell(row)].append(row)
        counts["wide"] += 1
    for _, items in sorted(cells.items()):
        items.sort(key=record_identity)
        options = ((items[i], items[j]) for i in range(len(items)) for j in range(i+1, len(items))) if audit else (
            combinations(items, 2))
        for a, b in options:
            counts["opportunities"] += 1
            if counts["opportunities"] % 256 == 0:
                budget()
            x, y = a["word"], b["word"]
            if x[0] == y[0]:
                counts["same_opening"] += 1
            elif x[-1] == y[-1]:
                counts["same_ending"] += 1
            else:
                counts["eligible"] += 1
                yield a, b
    assert counts["opportunities"] == counts["same_opening"] + counts["same_ending"] + counts["eligible"]
    yield dict(counts)


def choice(a, b, role, forecast, audit):
    keys_left, keys_right = (predictors(w, role) for w in (a, b))
    aa, ab = (forecast(keys_left, sign) for sign in (a[-1], b[-1]))
    ba, bb = (forecast(keys_right, sign) for sign in (a[-1], b[-1]))
    scores = []
    for p, q, r, s in zip(aa, ab, ba, bb, strict=True):
        true, alternate = p*s, q*r
        exact_prob = true/(true + alternate)
        if audit:
            true_log = log2(p)+log2(s)
            alternative_log = log2(q)+log2(r)
            m = max(true_log, alternative_log)
            score = true_log - m - log2(2.**(true_log-m) + 2.**(alternative_log-m))
            assert abs(score - log2(exact_prob)) < 1e-10
        else:
            score = log2(exact_prob)
        scores.append(score)
    assert aa[0] == ba[0] and ab[0] == bb[0]
    assert abs(scores[0]+1) < 1e-10
    if a[-4] == b[-4]:
        assert aa[1] == ba[1] and ab[1] == bb[1] and abs(scores[1]+1) < 1e-10
    return (-1., *scores[1:], -1.)


def group_record(pairs, forecast, stock, audit, budget):
    sums = {tag: [0.] * len(MODELS) for tag in PANELS}
    total = Counter()
    proof = sha256()
    for i, (a, b) in enumerate(pairs):
        x, y = a["word"], b["word"]
        assert a["group"] == b["group"] and focal_cell(a) == focal_cell(b)
        alternate = (x[:-1] + y[-1], y[:-1] + x[-1])
        known = tuple(w in stock for w in (x, y, *alternate))
        tags = ["FULL"]
        if x[-4] == y[-4]:
            tags.append("SAME_THREE")
        if sum(known[:2]) == sum(known[2:]):
            tags.append("STOCK_MATCHED")
        if (x.startswith("q"), x.endswith("y")) == (y.startswith("q"), y.endswith("y")):
            tags.append("MARKER_MATCHED")
        if not any(known):
            tags.append("ALL_UNFAMILIAR")
        bits = choice(x, y, a["role"], forecast, audit)
        assert all(s <= 1e-10 for s in bits)
        for tag in tags:
            total[tag] += 1
            sums[tag] = [s + t for s, t in zip(sums[tag], bits, strict=True)]
        proof.update(encode([record_identity(a), record_identity(b), a["page"], tags,
                             sha256(encode([x, y])).hexdigest()]))
        if i % 128 == 0:
            budget()
    return dict(panels={k: dict(n=total[k], scores=sums[k]) for k in PANELS},
                roster_sha256=proof.hexdigest())


def assess(book, panel, seed, audit):
    active = {g: r["panels"][panel] for g, r in book.items() if r["panels"][panel]["n"]}
    n = sum(r["n"] for r in active.values())
    floor, group_floor = PANELS[panel]
    ready = n >= floor and len(active) >= group_floor
    tests = {}
    for j, (label, (a, b)) in enumerate(CONTRASTS.items()):
        effect = {g: (p["scores"][a]-p["scores"][b])/p["n"] for g, p in active.items()}
        tests[label] = memory.infer(effect, seed+j, audit, .02) if ready else dict(status="UNASSESSABLE")
    return dict(support=dict(slots=n, groups=len(active), passes=ready), tests=tests)


def verdict(views):
    results = [v["panels"]["FULL"]["tests"] for v in views.values()]
    if any(r["ADDED_OPENING_OVER_THREE"]["status"] == "UNASSESSABLE" for r in results):
        return "UNASSESSABLE_ENDING_ASSIGNMENT"
    if all(r["ADDED_OPENING_OVER_THREE"]["status"] == r["ADDED_OPENING_OVER_FAIR"]["status"]
           == "POSITIVE" for r in results):
        return "OPENING_INFORMATION_BEYOND_THREE_SIGNS"
    if all(r["ADDED_OPENING_OVER_THREE"]["status"] in ("NEGATIVE", "EQUIVALENT")
           and r["THREE_OVER_FAIR"]["status"] == "POSITIVE" for r in results):
        return "THREE_SIGN_MODEL_SUFFICIENT_FOR_COMPARISON"
    return "OPEN_OR_MIXED"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    material = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, view in enumerate(VIEWS):
        rows = material[view]
        assert len(rows) == (5000, 12676)[vi]
        groups = defaultdict(list)
        for r in rows:
            groups[r["group"]].append(r)
        census, rosters = {}, {}
        for g, members in sorted(groups.items()):
            built = list(same_cell_pairs(members, audit, budget))
            census[g] = built.pop()
            assert census[g]["eligible"] == len(built)
            if built:
                rosters[g] = built
        plan, book = {}, {}
        checkpoint(dict(stage="CANDIDATE_CENSUS", view=view, n=sum(map(len, rosters.values())), groups=len(rosters)))
        for fold in range(5):
            held = [g for g in sorted(rosters) if folds[g] == fold]
            if not held:
                continue
            build = [r for r in rows if r["fold"] != fold]
            train = {r["group"] for r in build}
            assert train and not train.intersection(held)
            stock = {r["word"] for r in build}
            forecast, fit_info = fit_rows(build, audit, budget)
            plan[str(fold)] = dict(train=sorted(train), held=held, train_words=len(build),
                                   stock_size=len(stock), fit=fit_info)
            checkpoint(dict(stage="FIT_SEALED", view=view, fold=fold))
            for g in held:
                book[g] = group_record(rosters[g], forecast, stock, audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=view, group=g, n=len(rosters[g])))
        assert set(book) == set(rosters)
        views[view] = dict(census=census, ledger=book, fits=plan,
                           panels={p: assess(book, p, 2144000+1000*vi+100*j, audit)
                                   for j, p in enumerate(PANELS)})
    return dict(outcome=verdict(views), source_policy_counts=policy, protected_access=False,
                models=MODELS, views=views)


def qualify():
    training = [{"word": w, "role": "INTERIOR"} for w in ("abccdr", "fbccds", "axccdr", "fxccds") for _ in range(10)]
    for audit in (False, True):
        forecast, _ = fit_rows(training, audit, lambda: None)
        for word in ("abccdr", "fbccds", "xbccds"):
            keys = predictors(word, "INTERIOR")
            columns = zip(*(forecast(keys, x) for x in ALPHABET), strict=True)
            assert all(sum(p) == 1 for p in columns)
        actual = choice("abccdr", "fbccds", "INTERIOR", forecast, audit)
        foil = choice("abccds", "fbccdr", "INTERIOR", forecast, audit)
        assert actual[0] == -1 and abs(actual[1]+1) < 1e-10 and actual[3] > -1
        assert max(abs(2**p+2**q-1) for p, q in zip(actual, foil, strict=True)) < 1e-12
        assert max(abs(p-q) for p, q in zip(actual, choice("fbccds", "abccdr", "INTERIOR", forecast, audit),
                                           strict=True)) < 1e-12
        assert not assess({}, "FULL", 2144000, audit)["support"]["passes"]


def owned_records():
    serial = "fghijklmnopqrstuvwxyz"
    groups = {}
    literals = dict(zip("abcdefghijklmnopqrstuvwxyz", ("A" + c for c in "123456789abcdefghijklmnopq"), strict=True))
    for row, split, folds in grouped.owned_records():
        words, units, spans = map(list, (row["tokens"], row["units"], row["spans"]))
        physical = row["locus_id"].split(".", 1)[0]
        index = groups.setdefault(physical, len(groups))
        middle = serial[index // len(serial)] + serial[index % len(serial)]
        line = int(row["locus_id"].rsplit(".", 1)[1])
        if len(words) >= 6 and line % 2 == 0:
            third = "c" if line % 4 == 0 else "d"
            for i, w in ((2, "a" + middle + third + "eor"), (3, "b" + middle + third + "eos")):
                words[i] = w
                units[i] = [literals[c] for c in w]
                spans[i] = [dict(start=j, end=j+1, code=literals[c], rule_line=1) for j, c in enumerate(w)]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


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
        assert all(panel["support"]["passes"] for view in result["views"].values()
                   for panel in view["panels"].values())
        assert result["outcome"] == "OPENING_INFORMATION_BEYOND_THREE_SIGNS"
        assert all(len(view["fits"]) == 5 for view in result["views"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["independent matched pair construction, forecasting counts and binary normalization",
                     "exact probability rows and exact ties for identical two- and three-sign contexts",
                     "strong owned head-dependent gain, full witnesses and all support companions"]))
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
