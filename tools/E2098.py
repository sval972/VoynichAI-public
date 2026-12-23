"""Test whether two simple latent spelling profiles replace local two-sign context."""
from collections import Counter, defaultdict
from hashlib import sha256
from functools import lru_cache
from math import exp2, fsum, log2, prod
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
from tools import E2097 as edge

memory, grouped = edge.memory, edge.grouped
base, page, encode, markers = grouped.base, grouped.page, grouped.encode, grouped.markers
spelling, reference = grouped.spelling, grouped.reference
SOURCE, VIEWS = grouped.SOURCE, grouped.VIEWS
OUT = "results/E2098"
REG = "data/metadata/E2098_registration.json"
PROTOCOL = "experiments/E2098_LATENT_OR_LOCAL_CONTEXT_PROTOCOL.md"
CODE = "tools/E2098.py"
HARD_SECONDS = 240
MODELS = ("LOCAL1", "LOCAL2", "REDRAW", "PAGE")
CONTRASTS = ((1, 0), (2, 0), (3, 0), (2, 1), (3, 1), (3, 2))
MARGINS = {k: edge.MARGINS[k] for k in ("ECHO1", "ECHO3", "REPLACEMENT", "UNFAMILIAR")}
PANELS = ("ALL", "NOVEL", *MARGINS)
ITERATIONS = 12
PSEUDOCOUNT = 20.
ALPHABET = tuple(grouped.ALPHABET)
INDEX = {c: i for i, c in enumerate(ALPHABET)}
STOP = len(ALPHABET)


def markov_prior(start, first, size):
    prior = np.zeros((size + 1, size + 1))
    prior[size, :size] = start
    prior[:size] = first[0, :, :]
    return prior


def latent_fit(words, counts, symbols, pooled, audit, budget):
    """Fixed-count fitting of two first-order profiles on the fitting words."""
    width = len(pooled)
    stop = width - 1
    tapes = [(stop, *seq, stop) for seq in symbols]
    rows = [[a * width + b for a, b in zip(tape, tape[1:])] for tape in tapes]
    starts = np.cumsum([0] + [len(row) for row in rows[:-1]])
    edges = np.asarray([e for row in rows for e in row])
    labels = np.repeat(np.arange(len(rows)), [len(row) for row in rows])
    count = np.asarray([counts[w] for w in words], dtype=float)
    assert edges.size and min(count) > 0.
    initial = (
        np.array([.85 if "i" in w[1:-1] else .15 for w in words]),
        np.array([.85 if sha256(w.encode()).digest()[0] < 128 else .15 for w in words]),
    )
    assert np.max(np.abs(pooled.sum(axis=1) - 1.)) < 1e-12 and pooled[stop, stop] == 0.
    trials = []
    for seed in initial:
        responsibility = seed
        for step in range(ITERATIONS + 1):
            matrices, weight = [], []
            for share in (responsibility, 1. - responsibility):
                w = count * share
                if audit:
                    # Directly accumulate weighted examples without flattening the row order.
                    observed = np.zeros(width**2)
                    for edges_in_word, multiplicity in zip(rows, w, strict=True):
                        np.add.at(observed, edges_in_word, multiplicity)
                else:
                    observed = np.bincount(edges, weights=w[labels], minlength=width**2)
                estimate = observed.reshape(width, width) + PSEUDOCOUNT * pooled
                matrices.append(estimate / estimate.sum(axis=1, keepdims=True))
                weight.append((float(w.sum()) + 1.) / (float(count.sum()) + 2.))
            logs = []
            for prior, transition in zip(weight, matrices, strict=True):
                values = np.log(transition.ravel()[edges])
                sums = np.bincount(labels, weights=values, minlength=len(rows)) if audit else np.add.reduceat(values, starts)
                logs.append(np.log(prior) + sums)
            likelihood = np.logaddexp(*logs)
            responsibility = np.exp(logs[0] - likelihood)
            assert np.all(np.isfinite(likelihood))
            if step % 4 == 0:
                budget()
        trials.append((float(np.dot(count, likelihood)), matrices, weight))
    pick = max(range(len(trials)), key=lambda j: (round(trials[j][0], 8), -j))
    objective, matrices, weight = trials[pick]
    assert min(weight) > 0. and abs(sum(weight) - 1.) < 1e-12
    return matrices, weight, dict(seed=pick, objectives=[x[0] for x in trials], selected_objective=objective,
                                  weights=weight, iterations=ITERATIONS)


def expand(transition):
    stop = len(transition) - 1
    return transition[stop, :stop], np.broadcast_to(transition[:stop], (stop + 1, stop, stop + 1))


def probability(word, start, law, index, audit):
    units = tuple(index[c] for c in word)
    stop = len(start)
    tape = (stop, *units, stop)
    transitions = [float(law[a, b, c]) for a, b, c in zip(tape, tape[1:], tape[2:])]
    value = (prod(reversed(transitions)) if audit else prod(transitions)) * float(start[units[0]])
    assert 0. < value <= 1.
    return value


def support_by_shape(stock, qflag, yflag, width, alphabet):
    if width == 1:
        total = sum(memory.flags(c) == (qflag, yflag) for c in alphabet)
    else:
        total = (1 if qflag else len(alphabet) - 1) * (1 if yflag else len(alphabet) - 1) * len(alphabet)**(width - 2)
    return total - stock


def project_model(start, law, stock, common, cap, index, audit):
    """Set every joint typed-shape probability to the common complete reference."""
    alphabet = tuple(index)
    raw = edge.raw_shapes(start, law, alphabet, cap, audit)
    known = defaultdict(list)
    for w in sorted(stock):
        known[edge.shape(w, stock)[:3]].append(probability(w, start, law, index, audit))
    raw_cell = {}
    for cell, target in common.items():
        n, qflag, yflag, familiar = cell
        rivals = known[cell[:3]]
        observed = fsum(rivals)
        unknown_count = support_by_shape(len(rivals), qflag, yflag, n, alphabet)
        assert unknown_count >= 0
        if familiar:
            mass = observed
        else:
            mass = float(raw[qflag, yflag][n]) - observed
            if not unknown_count:
                assert abs(mass) <= float(raw[qflag, yflag][n]) * 1e-9
                mass = 0.
        assert (mass > 0.) == (target > 0.) and mass >= 0.
        raw_cell[cell] = mass

    @lru_cache(maxsize=12000)
    def score(w):
        cell = edge.shape(w, stock)
        assert common[cell] > 0. and raw_cell[cell] > 0.
        p = common[cell] * probability(w, start, law, index, audit) / raw_cell[cell]
        assert 0. < p <= common[cell] * (1. + 1e-9)
        return p
    return score, [[*k, p] for k, p in sorted(raw_cell.items())]

def fitted(build, cap, audit, budget):
    _, novelty, shapes, common_meta, shape_proof = edge.fitted(build, cap, audit, budget)
    stock = {r["word"] for r in build}
    by_role = defaultdict(Counter)
    for row in build:
        by_role[row["role"]][row["word"]] += 1
    laws, weights, meta = {}, {}, {}
    for role, counts in sorted(by_role.items()):
        words = sorted(counts)
        sequences = [tuple(INDEX[c] for c in w) for w in words]
        pooled_rows = [seq for w, seq in zip(words, sequences, strict=True) for _ in range(counts[w])]
        start, tables = grouped.transitions(pooled_rows, ALPHABET, audit)
        prior = markov_prior(start, tables[0], STOP)
        matrices, w, fit = latent_fit(words, counts, sequences, prior, audit, budget)
        components = [(start, tables[0]), (start, tables[1]), *(expand(t) for t in matrices)]
        projected = [project_model(a, b, stock, shapes[role], cap, INDEX, audit) for a, b in components]
        laws[role] = [p[0] for p in projected]
        weights[role] = w
        meta[role] = dict(fit=fit, raw_shapes=[p[1] for p in projected], unique_words=len(words),
                          words=counts.total())
        budget()

    @lru_cache(maxsize=20000)
    def q(word, role):
        return tuple(f(word) for f in laws[role])
    return q, weights, novelty, dict(ref=common_meta, common_shape=shape_proof, latent=meta)


def mix(p, weights):
    return p[0], p[1], fsum(a * b for a, b in zip(p[2:], weights[0], strict=True)), fsum(
        a * b for a, b in zip(p[2:], weights[1], strict=True))


def posterior_prior(prior, cumulative):
    terms = [log2(w) + evidence for w, evidence in zip(prior, cumulative, strict=True)]
    prefix = max(terms)
    linear = [exp2(t - prefix) for t in terms]
    total = fsum(linear)
    return tuple(v / total for v in linear)


def update_log_weights(log_weights, component_probs, output_bits):
    return tuple(w + log2(p) - output_bits for w, p in zip(log_weights, component_probs, strict=True))


def evaluate_group(rows, fit, stock, variants, audit, budget):
    q, weights, novelty, _ = fit
    history = defaultdict(list)
    sequential = {}
    cumulative = defaultdict(lambda: (0., 0.))
    scores, unfamiliar, events = [], [], defaultdict(list)
    proof = sha256()
    for i, row in enumerate(rows):
        if i % 256 == 0:
            budget()
        word, role, place = (row[k] for k in ("word", "role", "page"))
        key = place, role
        past = history[key]
        starting = weights[role]
        if audit:
            active = posterior_prior(starting, cumulative[key])
        else:
            log_weights = sequential.get(key, tuple(map(log2, starting)))
            active = tuple(exp2(w) for w in log_weights)
        mixture = starting, active
        p = q(word, role)
        evaluated = mix(p, mixture)
        assert all(0. < val <= 1. for val in evaluated)
        bits = tuple(log2(val) for val in evaluated)
        scores.append(bits)
        new = word not in stock
        if new:
            unfamiliar.append(bits)
        events["UNFAMILIAR"].append((int(new), (novelty[role],) * len(MODELS)))
        kinds = ["UNFAMILIAR"]
        if len(past) >= 3:
            for name, lag in (("ECHO1", 1), ("ECHO3", 3)):
                a = past[-lag]
                events[name].append((int(a == word), mix(q(a, role), mixture)))
                kinds.append(name)
        if past and past[-1] in stock:
            close = variants(past[-1])
            mass = [fsum(q(w, role)[m] for w in close) for m in range(len(MODELS))]
            events["REPLACEMENT"].append((int(word in close), mix(mass, mixture)))
            kinds.append("REPLACEMENT")
        proof.update(encode([row["locus"], row["i"], role, len(past), sha256(encode(word)).hexdigest(), new, kinds]))
        if audit:
            cumulative[key] = tuple(a + log2(b) for a, b in zip(cumulative[key], p[2:], strict=True))
        else:
            sequential[key] = update_log_weights(log_weights, p[2:], bits[3])
        past.append(word)

    def sums(values):
        return [fsum(row[m] for row in values) for m in range(len(MODELS))]
    return dict(all=dict(n=len(scores), sums=sums(scores)), novel=dict(n=len(unfamiliar), sums=sums(unfamiliar)),
                events={n: dict(n=len(vals), observed=sum(v[0] for v in vals), expected=sums([v[1] for v in vals]))
                        for n, vals in events.items()}, identity_sha256=proof.hexdigest())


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
    rows = [r["panels"]["ALL"]["tests"] for r in views.values()]

    def both(label, status):
        return all(r[label]["status"] == status for r in rows)
    if any(t["status"] == "UNASSESSABLE" for r in rows for t in r.values()):
        return "UNASSESSABLE"
    if all(both(m + "_OVER_LOCAL2", "NEGATIVE") for m in ("REDRAW", "PAGE")) and both("LOCAL2_OVER_LOCAL1", "POSITIVE"):
        return "DIRECT_CONTEXT_ADVANTAGE"
    for m in ("PAGE", "REDRAW"):
        if all(both(m + "_OVER_" + r, "POSITIVE") for r in ("LOCAL2", "LOCAL1")):
            orientation = "POSITIVE" if m == "PAGE" else "NEGATIVE"
            if both("PAGE_OVER_REDRAW", orientation):
                return m + "_PROFILE_ADVANTAGE"
    if all(both(m + "_OVER_LOCAL2", "POSITIVE") for m in ("REDRAW", "PAGE")):
        return "LATENT_ADVANTAGE_TIME_SCALE_OPEN"
    if (any(both(m + "_OVER_LOCAL2", "EQUIVALENT") for m in ("REDRAW", "PAGE")) and
            both("LOCAL2_OVER_LOCAL1", "POSITIVE")):
        return "SHORT_PROFILES_MATCH_LOCAL2"
    return "OPEN"


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = markers.edits.parse_records(raw, split, folds, audit, budget, owned)
    recorded = grouped.input_rows(raw, entries, audit, budget)
    views = {}
    for vi, v in enumerate(VIEWS):
        rows = recorded[v]
        assert len(rows) == (5000, 12676)[vi]
        cap = max(len(r["word"]) for r in rows)
        ids = sorted({r["fold"] for r in rows})
        assert len(ids) == 5
        by_group = defaultdict(list)
        for r in rows:
            by_group[r["group"]].append(r)
        ledger, receipts = {}, {}
        for held in ids:
            build = [r for r in rows if r["fold"] != held]
            g_fit = {r["group"] for r in build}
            g_hold = {g for g in by_group if folds[g] == held}
            assert g_fit and g_hold and not (g_fit & g_hold) and g_fit | g_hold == set(by_group)
            fit = fitted(build, cap, audit, budget)
            stock = {r["word"] for r in build}
            neighbors = memory.neighbors(stock, audit)
            receipts[str(held)] = dict(train=sorted(g_fit), held=sorted(g_hold), train_slots=len(build),
                                       stock_sha256=sha256(encode(sorted(stock))).hexdigest(), fit=fit[-1])
            checkpoint(dict(stage="FIT_SEALED", view=v, fold=held))
            for g in sorted(g_hold):
                assert g not in ledger
                ledger[g] = evaluate_group(by_group[g], fit, stock, neighbors, audit, budget)
                checkpoint(dict(stage="GROUP_COMPLETE", view=v, group=g, slots=ledger[g]["all"]["n"]))
        seed = 2098000 + 1000 * vi
        views[v] = dict(panels={k: assess(ledger, k, seed + 100 * j, audit) for j, k in enumerate(PANELS)},
                        ledger=ledger, fits=receipts, attempted_slots=len(rows), max_width=cap)
    return dict(outcome=verdict(views), views=views, source_policy_counts=policy, protected_access=False)

def qualify():
    from itertools import product

    alphabet = tuple("aiqy")
    index = {c: i for i, c in enumerate(alphabet)}
    cap = 3
    stock = {"aaa", "iii", "a", "ia", "iyy", "qya"}
    words = ["".join(w) for n in range(1, cap + 1) for w in product(alphabet, repeat=n)]
    first = np.array([[.51, .15, .07, .07, .2]] * 4 + [[.61, .21, .09, .09, 0.]])
    second = first[[1, 0, 2, 3, 4]][:, [1, 0, 2, 3, 4]]
    common = Counter()
    all_raw = {}
    for w in words:
        raw = fsum(probability(w, *expand(t), index, False) for t in (first, second)) / 2
        all_raw[w] = raw
    normalizer = fsum(all_raw.values())
    for w, raw in all_raw.items():
        common[edge.shape(w, stock)] += raw / normalizer
    common[1, True, True, False] = 0.
    for n in range(1, cap + 1):
        for qflag, yflag in edge.FLAGS:
            for known in (True, False):
                common.setdefault((n, qflag, yflag, known), 0.)
    for audit in (True, False):
        p = [project_model(*expand(t), stock, common, cap, index, audit)[0] for t in (first, second)]
        for law in p:
            for key, expected in common.items():
                total = fsum(law(w) for w in words if edge.shape(w, stock) == key)
                assert abs(total - expected) < 1e-13
        starting = (.5, .5)
        a, b = (law("aaa") for law in p), (law("iii") for law in p)
        a, b = tuple(a), tuple(b)
        obs = mix((a[0], a[1], *a), (starting, posterior_prior(starting, (0., 0.))))
        assert obs[2] == obs[3]
        post = posterior_prior(starting, tuple(log2(t) for t in a))
        aa = mix((a[0], a[1], *a), (starting, post))
        ab = mix((b[0], b[1], *b), (starting, post))
        assert aa[3] > aa[2] and ab[3] < ab[2]
        plant = Counter({"aqiaqia": 500, "aqyaqya": 500, "ia": 4, "iyy": 3, "qya": 2})
        patterns = sorted(plant)
        symbols = [tuple(index[c] for c in w) for w in patterns]
        model, mix_prior, _ = latent_fit(patterns, plant, symbols, (first+second)/2, audit, lambda: None)
        assert all(.4 < w < .6 for w in mix_prior)
        contrast = [m[index["q"], index["i"]] - m[index["q"], index["y"]] for m in model]
        assert min(contrast) < -.3 and max(contrast) > .3

    # A page may favor a style beyond floating point's linear range.
    # Preserve the log evidence so later observations can change the forecast.
    evidence = (-1200., 0.)
    assert exp2(evidence[0]) == 0.
    returned = update_log_weights(evidence, (.1, .01), log2(.01))
    assert returned[0] > evidence[0] and returned[1] == 0.
    for _ in range(420):
        terms = tuple(w + log2(p) for w, p in zip(returned, (.1, .01), strict=True))
        scale = max(terms)
        bits = scale + log2(fsum(exp2(x - scale) for x in terms))
        returned = update_log_weights(returned, (.1, .01), bits)
    assert exp2(returned[0]) > .999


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
        assert all(len(m["fit"]["weights"]) == 2 for v in result["views"].values()
                   for z in v["fits"].values() for m in z["fit"]["latent"].values())
    except BaseException as error:
        base.write(out + "/original_owned_failure.json", dict(error_type=type(error).__name__,
                   error=str(error), source_payload_reads=0))
        raise
    base.write(out + "/qualification.json", dict(status="PASS", source_payload_reads=0, protected_payload_reads=0,
                 complete=receipt, checks=["complete shared flag and vocabulary budgets over finite enumerated support",
                     "strictly different persistence example and first-word identity", "learn both planted styles and recover from subnormal posterior",
                     "independent full-size fitting, causal forecast and readout"]))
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
