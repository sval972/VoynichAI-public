"""Compare causal last-word and page-memory laws at the same adjacent kernel."""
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
sys.setrecursionlimit(max(sys.getrecursionlimit(), 1600))
from tools import E2090 as allocation, E2089 as grouped

spelling = grouped.spelling
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
reference = grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2096"
REG = "data/metadata/E2096_registration.json"
PROTOCOL = "experiments/E2096_ADJACENT_MATCHED_MEMORY_PROTOCOL.md"
CODE = "tools/E2096.py"
HARD_SECONDS = 240
MODELS = ("FRESH", "LAST", "PAGE")
CONTRASTS = ((2, 1), (2, 0), (1, 0))
MARGINS = {"ECHO1": F(5, 1000), "ECHO3": F(5, 1000), "WIDTH": F(2, 100),
           "UNFAMILIAR": F(5, 100), "REPLACEMENT": F(5, 1000)}
PANELS = ("ALL", "NOVEL", *MARGINS)


def fitted(build, cap, audit, budget):
    score, novelty, evidence = allocation.fitted_laws(build, cap, audit, budget)

    @lru_cache(maxsize=20000)
    def q(word, role):
        return 2. ** score(word, role)[0][1]

    widths = {r: w[2] for r, w in evidence["grouped_fit"]["widths"].items()}
    return q, novelty, widths, evidence


def calibration(rows, q, audit, budget):
    groups = defaultdict(list)
    if audit:
        tapes = defaultdict(list)
        for row in rows:
            tapes[row["group"], row["page"], row["role"]].append(row["word"])
        for (g, _, role), words in tapes.items():
            budget()
            groups[g].extend((int(old == new), q(old, role)) for old, new in zip(words, words[1:]))
        groups = {g: v for g, v in groups.items() if v}
    else:
        last = {}
        for i, r in enumerate(rows):
            if i % 256 == 0:
                budget()
            w, role, p = (r[k] for k in ("word", "role", "page"))
            key = p, role
            if key in last:
                groups[r["group"]].append((int(w == last[key]), q(last[key], role)))
            last[key] = w
    counts = {g: dict(n=len(values), observed=sum(v[0] for v in values), baseline=fsum(v[1] for v in values))
              for g, values in groups.items()}
    support = dict(opportunities=sum(r["n"] for r in counts.values()), groups=len(counts))
    n = len(counts)
    observed = fsum(r["observed"] / r["n"] for r in counts.values()) / n if n else None
    baseline = fsum(r["baseline"] / r["n"] for r in counts.values()) / n if n else None
    raw = None if baseline is None or baseline >= 1. else (observed - baseline) / (1. - baseline)
    ok = support["opportunities"] >= 300 and support["groups"] >= 6 and raw is not None and raw < 1.
    return dict(support=support, cells=counts, observed=observed, baseline=baseline, raw=raw,
                passed=ok, h=max(0., raw) if ok else None)


def mixture(prob, h, n, last_yes, past_count, audit):
    assert 0 <= past_count <= n and last_yes in (0, 1) and last_yes <= past_count
    assert 0 <= prob <= 1 and 0 <= h < 1
    if n == 0:
        return (prob,) * 3
    previous = (1. - h) * prob + h * last_yes
    if audit:
        shared = ((1. - h) * prob + h * past_count) / (1. - h + h * n)
    else:
        weight = h * n / (1. - h + h * n)
        shared = (1. - weight) * prob + weight * past_count / n
    if n == 1:
        assert abs(shared - previous) < 1e-12
    assert 0 <= shared <= 1. + 1e-12 and 0 <= previous <= 1. + 1e-12
    return prob, previous, shared


def anchored(prob, h, lag):
    rate = h**lag
    return prob, (1. - rate) * prob + rate, (1. - h) * prob + h


def flags(word):
    return word.startswith("q"), word.endswith("y")


def neighbors(stock, audit):
    if audit:
        @lru_cache(maxsize=10000)
        def candidates(word):
            f = flags(word)
            return tuple(sorted(w for j, a in enumerate(word) for b in grouped.ALPHABET if a != b
                                if (w := word[:j] + b + word[j + 1:]) in stock and flags(w) == f))
        return candidates
    table = defaultdict(list)

    def keys(w):
        head = (len(w), *flags(w))
        return [(head, j, w[:j] + w[j + 1:]) for j in range(len(w))]

    for word in sorted(stock):
        for k in keys(word):
            table[k].append(word)

    @lru_cache(maxsize=10000)
    def candidates(word):
        return tuple(sorted({v for k in keys(word) for v in table[k] if v != word}))
    return candidates


def slot(word, role, previous, counts, width_counts, unknown_count, q, novelty, widths, stock, variants, h, audit):
    n = len(previous)
    nearest = previous[-1] if n else None
    probability = q(word, role)
    unseen = int(word not in stock)
    logs = tuple(log2(p) for p in mixture(probability, h, n, int(nearest == word), counts[word], audit))
    events = {"UNFAMILIAR": (unseen, mixture(novelty[role], h, n, int(n > 0 and nearest not in stock),
                                            unknown_count, audit))}
    if n >= 3:
        for lag, name in ((1, "ECHO1"), (3, "ECHO3")):
            older = previous[-lag]
            p = anchored(q(older, role), h, lag)
            events[name] = int(older == word), p
    if n:
        width = len(nearest)
        base_prob = widths[role][width] - q(nearest, role)
        assert base_prob >= -1e-12
        repeats = width_counts[width] - counts[nearest]
        events["WIDTH"] = int(len(word) == width and word != nearest), mixture(
            max(0., base_prob), h, n, 0, repeats, audit)
        if nearest in stock:
            options = variants(nearest)
            total = fsum(q(w, role) for w in options)
            assert total <= base_prob + 1e-10
            events["REPLACEMENT"] = int(word in options), mixture(
                total, h, n, 0, sum(counts[w] for w in options), audit)
    return unseen, logs, events


def evaluate_group(rows, fit, stock, variants, h, audit, budget):
    q, novelty, widths, _ = fit
    histories = defaultdict(list)
    word_counts = defaultdict(Counter)
    width_counts = defaultdict(Counter)
    unseen_counts = Counter()
    scores, unfamiliar, event_rows = [], [], defaultdict(list)
    proof = sha256()
    for i, r in enumerate(rows):
        if i % 256 == 0:
            budget()
        word, role, p = (r[k] for k in ("word", "role", "page"))
        k = p, role
        past = histories[k]
        if audit:
            counts, lengths = Counter(past), Counter(map(len, past))
            n_novel = sum(w not in stock for w in past)
        else:
            counts, lengths = word_counts[k], width_counts[k]
            n_novel = unseen_counts[k]
        unknown, bits, evaluation = slot(word, role, past, counts, lengths, n_novel, q, novelty, widths,
                                         stock, variants, h, audit)
        scores.append(bits)
        if unknown:
            unfamiliar.append(bits)
        for name, value in evaluation.items():
            event_rows[name].append(value)
        proof.update(encode([r["locus"], r["i"], role, len(past),
                             sha256(encode(word)).hexdigest(), unknown, sorted(evaluation)]))
        past.append(word)
        if not audit:
            counts[word] += 1
            lengths[len(word)] += 1
            unseen_counts[k] += unknown
    folded = {name: dict(n=len(values), observed=sum(r[0] for r in values),
                         expected=[fsum(r[1][j] for r in values) for j in range(3)])
              for name, values in event_rows.items()}
    assert ("ECHO1" in folded) == ("ECHO3" in folded)
    if "ECHO1" in folded:
        assert folded["ECHO1"]["n"] == folded["ECHO3"]["n"]
        assert abs(folded["ECHO1"]["expected"][1] - folded["ECHO1"]["expected"][2]) < 1e-9
    return dict(all=dict(n=len(scores), sums=[fsum(x[j] for x in scores) for j in range(3)]),
                novel=dict(n=len(unfamiliar), sums=[fsum(x[j] for x in unfamiliar) for j in range(3)]),
                events=folded, identity_sha256=proof.hexdigest())


def infer(values, seed, audit, margin):
    scores = {}
    for g, value in values.items():
        z = F(str(value))
        scores[g] = [z - reference.EPS, z + reference.EPS]
    return spelling.estimate(scores, seed, audit, margin)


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
                tests[label] = infer(score, seed + i, audit, reference.MARGIN)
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
            result["tests"][m] = infer(rates, seed + i, audit, MARGINS[name])
    if data:
        result["observed"] = fsum(r["observed"] / r["n"] for r in data.values()) / len(data)
        result["expected"] = [fsum(r["expected"][i] / r["n"] for r in data.values()) / len(data) for i in range(3)]
    return result


def verdict(views):
    if any(not obj["calibrated"] for obj in views.values()):
        return "UNASSESSABLE_CALIBRATION"
    data = [r["panels"]["ALL"]["tests"] for r in views.values()]
    flags = {t: [p[t]["status"] for p in data] for t in ("PAGE_OVER_LAST", "PAGE_OVER_FRESH", "LAST_OVER_FRESH")}
    if flags["PAGE_OVER_LAST"] == flags["PAGE_OVER_FRESH"] == ["POSITIVE"] * 2:
        return "PAGE_SCORE_ADVANTAGE"
    if flags["PAGE_OVER_LAST"] == ["NEGATIVE"] * 2 and flags["LAST_OVER_FRESH"] == ["POSITIVE"] * 2:
        return "LAST_SCORE_ADVANTAGE"
    return "UNASSESSABLE" if any("UNASSESSABLE" in z for z in flags.values()) else "OPEN"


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
            q, _, _, meta = fit
            rate = calibration(calibrate, q, audit, budget)
            stock = {r["word"] for r in build}
            variants = neighbors(stock, audit)
            receipts[str(held)] = dict(train=sorted(g_fit), calibration=sorted(g_cal), held=sorted(g_hold),
                                     calibration_fold=calibration_fold, train_slots=len(build), calibration_slots=len(calibrate),
                                     rate=rate, vocabulary_sha256=sha256(encode(sorted(stock))).hexdigest(), q_meta=meta)
            checkpoint(dict(stage="FIT_SEALED", view=v, fold=held, calibration_fold=calibration_fold, h=rate["h"]))
            if not rate["passed"]:
                continue
            for g in sorted(g_hold):
                ledger[g] = evaluate_group(grouped_rows[g], fit, stock, variants, rate["h"], audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, slots=ledger[g]["all"]["n"]))
        seed = 2096000 + 1000 * vi
        views[v] = dict(panels={k: assess(ledger, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)},
                        ledger=ledger, fits=receipts, attempted_slots=len(rows),
                        max_width=cap, calibrated=all(row["rate"]["passed"] for row in receipts.values()))
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)


def qualify():
    grouped.qualify()
    q = (F(2, 7), F(3, 7), F(2, 7))
    h = F(1, 8)
    scored = {}
    for trail in product(range(3), repeat=4):
        total = [q[trail[0]]] * 3
        for i, current in enumerate(trail[1:], 1):
            old = trail[:i]
            last = int(old[-1] == current)
            sightings = old.count(current)
            p = ((1 - h) * q[current] + h * last,
                 ((1 - h) * q[current] + h * sightings) / (1 - h + h * i))
            exact = (q[current], *p)
            for audit in (True, False):
                approximate = mixture(float(q[current]), float(h), i, last, sightings, audit)
                assert max(abs(a - float(b)) for a, b in zip(approximate, exact, strict=True)) < 1e-12
            total = [a * b for a, b in zip(total, exact, strict=True)]
        scored[trail] = total
    assert all(sum(row[i] for row in scored.values()) == 1 for i in range(3))
    for a, b in product(range(3), repeat=2):
        pairs = [sum(row[i] for w, row in scored.items() if (w[0], w[1]) == (a, b)) for i in range(3)]
        assert pairs[1] == pairs[2] == q[a] * ((1 - h) * q[b] + h * int(a == b))
        lag = [sum(row[i] for w, row in scored.items() if (w[0], w[3]) == (a, b)) for i in range(3)]
        assert lag[1] == q[a] * ((1 - h**3) * q[b] + h**3 * int(a == b))
        assert lag[2] == pairs[2]
    for row in scored:
        assert scored[row][2] == scored[row[::-1]][2] == scored[tuple(sorted(row))][2]
    stock = {"abc", "abd", "aec", "qbc", "aby", "dab"}
    assert neighbors(stock, True)("abc") == neighbors(stock, False)("abc") == ("abd", "aec")
    assert all(x > 0. for x in mixture(.002, .15, 3, 0, 0, False))
    check = dict(panels={}, calibrated=False)
    assert verdict({"a":check, "b":check}) == "UNASSESSABLE_CALIBRATION"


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
                 complete=receipt, checks=["exact first-two joint identity and differing lag-three kernels",
                     "exchangeable whole stream and independent causal counts",
                     "finite variant event and unheard words", "both full-volume disjoint-fit paths"]))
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
