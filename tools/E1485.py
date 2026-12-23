"""Ordered endpoint dependence inside the established shared spelling profile."""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import gzip
import json
from math import comb, exp, fsum, log
from pathlib import Path
from random import Random
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as prior
from tools.E1389 import calibrate

base, archive, encode = prior.base, prior.archive, prior.encode
OUT, REG = "results/E1485", "data/metadata/E1485_registration.json"
CAP, SECONDS = 32*1024**2, 600
LAWS = ("profile", "compact", "full")
METRICS = ("full_compact", "full_profile", "compact_profile")
LN2 = prior.LN2


def endpoint_masses(component, audit):
    """Absorbing word process, retaining an explicit unallocated-tail bound."""
    letters = component.alphabet
    n = len(letters)
    initial = np.array([float(component.initial[c]) for c in letters])
    first = [component.row((prior.prior.START, c)) for c in letters]
    ending = initial*np.array([float(r[prior.prior.EOS]) for r in first])
    alive = initial[:, None]*np.array([[float(r[c]) for c in letters] for r in first])
    rows = [[component.row((a, b)) for b in letters] for a in letters]
    stop = np.array([[float(r[prior.prior.EOS]) for r in group] for group in rows])
    transition = np.array([[[float(r[c]) for c in letters] for r in group] for group in rows])
    for length in range(2, 2049):
        if audit:
            ending += np.array([fsum(alive[a, b]*stop[a, b] for a in range(n)) for b in range(n)])
            alive = np.array([[fsum(alive[a, b]*transition[a, b, c] for a in range(n))
                               for c in range(n)] for b in range(n)])
        else:
            ending += np.sum(alive*stop, axis=0)
            alive = np.einsum("ab,abc->bc", alive, transition)
        residual = float(alive.sum())
        if residual <= 1e-16 and residual/min(ending) < 1e-10:
            break
    else:
        raise ArithmeticError("endpoint tail cap")
    normalization_error = abs(float(ending.sum())+residual-1)
    assert normalization_error < 1e-12 and np.all(ending > 0)
    ending /= ending.sum()
    assert residual/min(ending) < 1e-10
    return ending, initial, dict(length=length, residual=residual, normalization_error=normalization_error)


def fit_tables(counts, left, right, letters, audit):
    # Same sixteen-event product-margin prior in the complete and projected tables.
    seed = counts+16*left[:, None]*right
    full = calibrate(seed, left, right, audit)
    lf = np.array([int(c == "y") for c in letters])
    rf = np.array([int(c == "q") for c in letters])
    lm = np.array([left[lf == i].sum() for i in range(2)])
    rm = np.array([right[rf == i].sum() for i in range(2)])
    assert min(lm) > 0 and min(rm) > 0
    small = np.array([[seed[np.ix_(lf == i, rf == j)].sum() for j in range(2)] for i in range(2)])
    flags = calibrate(small, lm, rm, audit)
    compact = np.array([[flags[lf[i], rf[j]]*right[j]/rm[rf[j]]
                         for j in range(len(letters))] for i in range(len(letters))])
    tables = dict(profile=np.tile(right, (len(left), 1)), compact=compact, full=full)
    certificates = {}
    for name, table in tables.items():
        row_error = float(np.max(np.abs(table.sum(axis=1)-1)))
        col_error = float(np.max(np.abs((left @ table)/right-1)))
        assert row_error < 1e-12 and col_error <= 1.02e-11 and np.all(table > 0)
        certificates[name] = dict(row_error=row_error, stationary_column_relative_error=col_error)
    return tables, certificates


def prepare(frame, annotations, audit):
    support, prepared = prior.prepare(frame, annotations, audit)
    letters = tuple(sorted(base.ALPHABET))
    indexes = {c: i for i, c in enumerate(letters)}
    events = []
    for row in frame:
        label = annotations[row["group"]]
        if label in ("A", "B"):
            words = row["line"].split(" ")[1:]
            pairs = [(words[j-1], words[j]) for j in range(1, len(words))] if audit else zip(words, words[1:])
            events.extend((row["fold"], label, indexes[a[-1]], indexes[b[0]]) for a, b in pairs)
    total = Counter(e[1:] for e in events)
    for fold, data in prepared.items():
        counts = total-Counter(e[1:] for e in events if e[0] == fold) if audit else Counter(e[1:] for e in events if e[0] != fold)
        data["boundaries"] = {label: np.array([[counts[label, a, b] for b in range(len(letters))]
                                               for a in range(len(letters))], dtype=float) for label in ("A", "B")}
        for label in ("A", "B"):
            support["fitting"][str(fold)][label]["junctions"] = int(data["boundaries"][label].sum())
        data["passes"] &= all(c.sum() >= 200 for c in data["boundaries"].values())
    support["passes"] &= all(d["passes"] for d in prepared.values())
    return support, prepared


def prefix_logs(words, model, tables, audit):
    letters = model.components[0].alphabet
    index = {c: i for i, c in enumerate(letters)}
    result = {}
    for law in LAWS:
        values = [0.]
        if audit:
            for k in range(1, len(words)+1):
                terms = []
                for z, component in enumerate(model.components):
                    density = model.log_priors[z]+fsum(component.word_log(w) for w in words[:k])
                    density += fsum(log(tables[z][law][index[words[j-1][-1]], index[words[j][0]]])
                                    -log(float(component.initial[words[j][0]])) for j in range(1, k))
                    terms.append(density)
                values.append(prior.prior.logsum(terms))
        else:
            posterior = list(model.log_priors)
            cumulative = 0.
            for j, word in enumerate(words):
                terms = []
                for z, component in enumerate(model.components):
                    term = posterior[z]+component.word_log(word)
                    if j:
                        term += log(tables[z][law][index[words[j-1][-1]], index[word[0]]])-log(float(component.initial[word[0]]))
                    terms.append(term)
                normalizer = prior.prior.logsum(terms)
                cumulative += normalizer
                values.append(cumulative)
                posterior = [t-normalizer for t in terms]
        result[law] = values
    assert max(abs(result[law][1]-result["profile"][1]) for law in LAWS) < 1e-12
    return result


def categorical(options, probabilities, rng, audit):
    cumulative, total = [], 0.
    for p in probabilities:
        total += float(p)
        cumulative.append(total)
    assert abs(total-1) < 1e-11
    cumulative[-1] = 1.
    u = rng.random()
    index = next(i for i, p in enumerate(cumulative) if u < p) if audit else bisect_right(cumulative, u)
    return options[index]


def draw_word(component, starts, rng, audit):
    word = categorical(component.alphabet, starts, rng, audit)
    for _ in range(128):
        key = (prior.prior.START, word) if len(word) == 1 else tuple(word[-2:])
        if key not in component.cdfs:
            row = component.row(key)
            component.cdfs[key] = tuple(row), tuple(row.values())
        options, ps = component.cdfs[key]
        c = categorical(options, ps, rng, audit)
        if c == prior.prior.EOS:
            return word
        assert len(word) < 128, "Generation word cap, preserve partial and stop"
        word += c
    raise AssertionError("Generation word cap")


def moments(words):
    a, b = prior.prior.observed_moments(words)
    return [a, b, sum(a.endswith("y") and b.startswith("q") for a, b in zip(words, words[1:]))]


def summarize(groups, audit, seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {metric: sampler([dict(group=g, glyphs=len(values),
             gain_bits=0. if abs(fsum(r[i] for r in values)) < len(values)*1e-10 else fsum(r[i] for r in values))
             for g, values in sorted(groups.items())], seed)["summary"] for i, metric in enumerate(METRICS)}


def score_view(support, prepared, audit, seed, budget, checkpoint):
    strata = {s: defaultdict(list) for s in ("all", "novel")}
    rows, fits = [], {}
    observed = defaultdict(lambda: [0, 0, 0, 0, 0])
    cohorts = {law: [defaultdict(lambda: [0, 0, 0]) for _ in range(39)] for law in LAWS}
    hashes = {law: [sha256() for _ in range(39)] for law in LAWS}
    letters = tuple(sorted(base.ALPHABET))
    index = {c: i for i, c in enumerate(letters)}
    for fold, data in prepared.items():
        budget()
        components = [prior.ProfileLaw(data["counts"], data["classes"][c], letters, audit) for c in ("A", "B")]
        model = prior.MixtureLaw(components, data["probability"], audit)
        tables, info = [], []
        for label, component in zip(("A", "B"), components, strict=True):
            budget()
            left, right, certificate = endpoint_masses(component, audit)
            fitted, checks = fit_tables(data["boundaries"][label], left, right, letters, audit)
            tables.append(fitted)
            info.append(dict(label=label, ending=left.tolist(), initial=right.tolist(), endpoint_certificate=certificate,
                             tables={k: t.tolist() for k, t in fitted.items()}, certificates=checks,
                             input_counts=data["boundaries"][label].astype(int).tolist()))
        fits[str(fold)] = dict(profiles=info, prior_A_exact=str(data["probability"]), groups=data["groups"],
                              count_digest=sha256(encode(data["counts"])).hexdigest(),
                              class_count_digests={c: sha256(encode(n)).hexdigest() for c, n in data["classes"].items()})
        for row, words in data["targets"]:
            budget()
            prefixes = prefix_logs(words, model, tables, audit)
            novelty, gains = [w not in data["counts"] for w in words], []
            for j, novel in enumerate(novelty):
                scores = {law: (p[j+1]-p[j])/LN2 for law, p in prefixes.items()}
                values = [scores["full"]-scores["compact"], scores["full"]-scores["profile"], scores["compact"]-scores["profile"]]
                if j == 0:
                    assert max(map(abs, values)) < 1e-12
                    values = [0., 0., 0.]
                gains.append(values)
                strata["all"][row["group"]].append(values)
                if novel:
                    strata["novel"][row["group"]].append(values)
            actual = moments(words)
            for k in range(3):
                observed[row["group"]][k] += actual[k]
            observed[row["group"]][3] += comb(len(words), 2)
            observed[row["group"]][4] += len(words)-1
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(novel=novelty, scores=gains, observed=actual, word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng = Random(seed+1000+100*fold+draw)
            for row, words in data["targets"]:
                budget()
                z = 0 if rng.random() < model.probability else 1
                seeds = [rng.getrandbits(64) for _ in words]
                component = components[z]
                for law in LAWS:
                    output = []
                    for j, word_seed in enumerate(seeds):
                        starts = [float(component.initial[c]) for c in letters] if not j else tables[z][law][index[output[-1][-1]]]
                        output.append(draw_word(component, starts, Random(word_seed), audit))
                    for k, value in enumerate(moments(output)):
                        cohorts[law][draw][row["group"]][k] += value
                    hashes[law][draw].update(encode([row["source_index"], output]))
        checkpoint(dict(fold=fold, fits=fits[str(fold)], rows=[r for r in rows if r["fold"] == fold],
                        generated_hashes={law: [h.hexdigest() for h in hs] for law, hs in hashes.items()}))
    denominators = [3, 3, 4]
    actual = [fsum(1000*values[k]/values[denominators[k]] for values in observed.values())/len(observed) for k in range(3)]
    predictions = {}
    for law, draws in cohorts.items():
        rates = [[fsum(1000*groups[g][k]/values[denominators[k]] for g, values in observed.items())/len(observed)
                  for k in range(3)] for groups in draws]
        predictions[law] = dict(rates=rates, groups=[dict(groups) for groups in draws], hashes=[h.hexdigest() for h in hashes[law]],
                               means=[fsum(r[k] for r in rates)/39 for k in range(3)],
                               low=[min(r[k] for r in rates) for k in range(3)], high=[max(r[k] for r in rates) for k in range(3)])
        p = predictions[law]
        p["calibrated"] = all(p["low"][k] <= actual[k] <= p["high"][k] and abs(actual[k]-p["means"][k]) <= (2 if k < 2 else 10)
                              for k in range(3))
    return dict(support=support, rows=sorted(rows, key=lambda r: r["source_index"]), fits=fits,
                summaries={s: summarize(g, audit, seed) for s, g in strata.items()},
                observed=dict(rates=actual, groups=dict(observed)), predictions=predictions)


def evaluate(read, audit, budget, checkpoint):
    meta = read(prior.META)
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ready = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        annotations = prior.labels(meta, view, split, folds)
        keys = ("source_index", "locus", "page", "group", "fold")
        joined = [{k: r[k] for k in keys} for r in meta["joins"] if r["view"] == view]
        assert sorted(joined, key=lambda r: r["source_index"]) == sorted([{k: r[k] for k in keys} for r in frame], key=lambda r: r["source_index"])
        ready[view] = prepare(frame, annotations, audit)
    if not all(d[0]["passes"] for d in ready.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(support=d[0]) for v, d in ready.items()})
    views = {v: score_view(*d, audit, 1484000+10000*i, budget, lambda record: checkpoint(dict(view=v, **record)))
             for i, (v, d) in enumerate(ready.items())}
    wins = all(d["summaries"][s][metric]["mean"] > .01 and d["summaries"][s][metric]["low"] > 0
               for d in views.values() for s in ("all", "novel") for metric in ("full_compact", "full_profile"))
    calibrated = all(d["predictions"]["full"]["calibrated"] for d in views.values())
    outcome = "UNRESOLVED"
    if wins:
        outcome = "FULL_SUPPORTED" if calibrated else "FULL_PREDICTIVE_ONLY"
    return dict(outcome=outcome, score_criterion=wins, generation_criterion=calibrated, views=views)


def selfcheck(audit):
    # Complete finite word supports allow exact summation over sequences and prefixes.
    letters = ("a", "q", "y")
    words = tuple(a+b for a in letters for b in letters)
    class Finite:
        alphabet = letters
        def __init__(self, shift):
            self.ps = {w: (1+(i+shift) % 9)/45 for i, w in enumerate(words)}
            self.initial = {a: fsum(p for w, p in self.ps.items() if w[0] == a) for a in letters}
        def word_log(self, word):
            return log(self.ps[word])
    from fractions import Fraction
    components = [Finite(0), Finite(4)]
    model = prior.MixtureLaw(components, Fraction(3, 7), audit)
    tables = []
    for c in components:
        left = np.array([fsum(p for w, p in c.ps.items() if w[-1] == a) for a in letters])
        right = np.array([c.initial[a] for a in letters])
        t, _ = fit_tables(np.array([[7., 2., 1.], [2., 8., 3.], [4., 1., 6.]]), left, right, letters, audit)
        other, _ = fit_tables(np.array([[7., 2., 1.], [2., 8., 3.], [4., 1., 6.]]), left, right, letters, not audit)
        for law in LAWS:
            assert np.max(np.abs(t[law]-other[law])) < 1e-10
        independent, _ = fit_tables(np.zeros((3, 3)), left, right, letters, audit)
        assert all(np.max(np.abs(v-right)) < 1e-12 for v in independent.values())
        tables.append(t)
    joints = {law: {} for law in LAWS}
    for seq in product(words, repeat=3):
        ps = prefix_logs(seq, model, tables, audit)
        other = prefix_logs(seq, model, tables, not audit)
        for law in LAWS:
            assert max(abs(a-b) for a, b in zip(ps[law], other[law], strict=True)) < 1e-12
            joints[law][seq] = exp(ps[law][-1])
    for law, joint in joints.items():
        assert abs(fsum(joint.values())-1) < 1e-10
        for j in range(3):
            for word in words:
                assert abs(fsum(p for seq, p in joint.items() if seq[j] == word)-exp(model.word_log(word))) < 1e-10
        for prefix in product(words, repeat=2):
            actual = fsum(p for seq, p in joint.items() if seq[:2] == prefix)
            assert abs(actual-exp(prefix_logs(prefix, model, tables, audit)[law][-1])) < 1e-10
    # A constant stopping probability has its first-sign distribution as final marginal.
    class Geometric:
        alphabet = letters
        initial = dict(zip(letters, (.2, .3, .5), strict=True))
        def row(self, _):
            return {**{c: .4*p for c, p in self.initial.items()}, prior.prior.EOS: .6}
    end, start, certificate = endpoint_masses(Geometric(), audit)
    assert np.max(np.abs(end-start)) < 1e-14 and certificate["residual"] <= 1e-16
    class RareGeometric(Geometric):
        initial = dict(zip(letters, (.2, .8-1e-25, 1e-25), strict=True))
    rare_end, rare_start, rare_certificate = endpoint_masses(RareGeometric(), audit)
    assert max(abs(rare_end-rare_start)) < 1e-14
    assert rare_certificate["residual"]/min(rare_end) < 1e-10
    assert rare_certificate["length"] > certificate["length"]
    return dict(finite_words=9, sequences=729, stationary_marginals=True, prefix_integration=True,
                compact_projection=True, no_interaction_limit=True, geometric_endpoint=True, rare_endpoint_relative_bound=True)


def main(audit, preflight):
    checks = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.sources()[phase] and checks == reg["scientific_checks"]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: ordered complete laws, marginals, prefix and endpoint checks passed")
        return
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed))
    start, consumed = time.monotonic(), []
    def budget():
        assert time.monotonic()-start < SECONDS
    try:
        with (ROOT/OUT/f"{phase}_source_journal.jsonl").open("x", encoding="utf8") as journal, \
             (ROOT/OUT/f"{phase}_progress.jsonl").open("x", encoding="utf8") as progress:
            def checkpoint(data):
                raw = encode(data)
                assert progress.tell()+len(raw) < CAP
                progress.write(raw.decode())
                progress.flush()
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                if path.endswith(".gz"):
                    raw = archive.read_once(path, allowed[path], cap=4*1024**2)
                else:
                    raw = (ROOT/path).read_bytes()
                    assert len(raw) < 4*1024**2 and sha256(raw).hexdigest() == allowed[path]
                return json.loads(raw)
            result = evaluate(read, audit, budget, checkpoint)
        assert set(consumed) == set(allowed)
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            prior.prior.compare(result, base.readgz(path))
        raw = encode(result)
        assert len(raw)+(ROOT/OUT/f"{phase}_progress.jsonl").stat().st_size < CAP
        output = f"{OUT}/{phase}.json.gz"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        budget()
        views = {v: {k: d[k] for k in ("support", "summaries") if k in d} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       score_criterion=result.get("score_criterion"), generation_criterion=result.get("generation_criterion"),
                       sources_consumed=consumed, outputs={output: base.sha(output)}, archive_bytes=len(raw), seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}, {receipt['seconds']:.2f} seconds")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
