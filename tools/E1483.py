"""Test one stationary copying pair inside a shared spelling profile."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from math import comb, exp, fsum, log
from pathlib import Path
from random import Random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT, REG = "results/E1483", "data/metadata/E1483_registration.json"
CAP, SECONDS = prior.CAP, 600
ZERO, LN2 = prior.prior.ZERO, prior.LN2
METRICS = ("edit_profile", "edit_copy", "copy_profile")
LAWS = ("profile", "copy", "edit")


def component_evidence(words, model, audit):
    bases, pairs = [], []
    for p, component in zip(model.log_priors, model.components, strict=True):
        if audit:
            values = [p+fsum(component.word_log(w) for w in words[:k]) for k in range(len(words)+1)]
        else:
            values = [p]
            for word in words:
                values.append(values[-1]+component.word_log(word))
        bases.append(values)
        pairs.append(prior.prior.pair_prefixes(words, component))
    return bases, pairs


def line_vectors(words, model, audit):
    bases, pairs = component_evidence(words, model, audit)
    normalizer = prior.prior.logsum(b[-1] for b in bases)
    posterior = [b[-1]-normalizer for b in bases]
    return [0., *[prior.prior.logsum(p+items[-1][side]-log(comb(len(words), 2))
                                    for p, items in zip(posterior, pairs, strict=True)) for side in range(2)]]


def fit(log_vectors, dimensions):
    # Concave simplex estimator from E1479, now given profile-integrated columns.
    vectors = []
    for values in log_vectors:
        values = values[:dimensions]
        top = max(values)
        vectors.append([exp(x-top) for x in values])
    vectors.append([1.]+[0.]*(dimensions-1))
    weights = [1/dimensions]*dimensions
    for _ in range(1000):
        mixes = [fsum(w*x for w, x in zip(weights, row, strict=True)) for row in vectors]
        gradient = [fsum(row[k]/p for row, p in zip(vectors, mixes, strict=True))/len(vectors) for k in range(dimensions)]
        if max(gradient)-1 <= 1e-7:
            break
        high = max(range(dimensions), key=lambda k: gradient[k])
        low = min((k for k in range(dimensions) if weights[k] > 0), key=lambda k: gradient[k])
        assert high != low
        direction = [row[high]-row[low] for row in vectors]
        ceiling = weights[low]
        def derivative(step):
            return fsum(d/(p+step*d) if p+step*d > 0 else -float("inf")
                        for d, p in zip(direction, mixes, strict=True))
        if derivative(ceiling) >= 0:
            step = ceiling
        else:
            left, right = 0., ceiling
            for _ in range(55):
                mid = (left+right)/2
                if derivative(mid) > 0:
                    left = mid
                else:
                    right = mid
            step = (left+right)/2
        weights[low] -= step
        weights[high] += step
    else:
        raise AssertionError("Joint mixture optimum certificate not reached")
    assert abs(sum(weights)-1) < 1e-12 and min(weights) >= 0 and weights[0] >= 1/len(vectors)-1e-7
    gap = max(fsum(row[k]/fsum(w*x for w, x in zip(weights, row, strict=True)) for row in vectors)
              /len(vectors)-1 for k in range(dimensions))
    assert gap <= 1.01e-7
    weights += [0.]*(3-dimensions)
    return weights, dict(weights=weights, gap=gap, lines=len(log_vectors))


def prefix_ratios(words, model, weight_sets, audit):
    bases, pairs = component_evidence(words, model, audit)
    denominator = comb(len(words), 2)
    result = {law: [] for law in weight_sets}
    for k in range(len(words)+1):
        normalizer = prior.prior.logsum(b[k] for b in bases)
        for law, weights in weight_sets.items():
            if audit:
                observed = [prior.prior.logsum(b[k]-normalizer+items[k][side] for b, items in zip(bases, pairs, strict=True))
                            for side in range(2)]
                value = prior.prior.mixture_log(observed, comb(k, 2), denominator, weights)
            else:
                joint = prior.prior.logsum(b[k]+prior.prior.mixture_log(items[k], comb(k, 2), denominator, weights)
                                          for b, items in zip(bases, pairs, strict=True))
                value = joint-normalizer
            result[law].append(value)
    assert all(abs(values[0])+abs(values[1]) < 1e-12 for values in result.values())
    for values in result.values():
        values[0] = values[1] = 0.
    return result


def summarize(groups, audit, seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for i, metric in enumerate(METRICS):
        sample = []
        for group, rows in sorted(groups.items()):
            n, gain = len(rows), fsum(row[i] for row in rows)
            sample.append(dict(group=group, glyphs=n, gain_bits=0. if abs(gain) < n*1e-10 else gain))
        result[metric] = sampler(sample, seed)["summary"]
    return result


def score_view(support, prepared, audit, seed, budget, checkpoint):
    strata = {s: defaultdict(list) for s in ("all", "novel")}
    rows, fits = [], {}
    observed = defaultdict(lambda: [0, 0, 0])
    cohorts = {law: [defaultdict(lambda: [0, 0]) for _ in range(39)] for law in LAWS}
    hashes = {law: [sha256() for _ in range(39)] for law in LAWS}
    for fold, data in prepared.items():
        budget()
        components = [prior.ProfileLaw(data["counts"], data["classes"][c], sorted(base.ALPHABET), audit) for c in ("A", "B")]
        model = prior.MixtureLaw(components, data["probability"], audit)
        vectors = [line_vectors(words, model, audit) for words in data["train"]]
        copy, copy_fit = fit(vectors, 2)
        edit, edit_fit = fit(vectors, 3)
        weights = dict(profile=[1., 0., 0.], copy=copy, edit=edit)
        fits[str(fold)] = dict(copy=copy_fit, edit=edit_fit, prior_A_exact=str(data["probability"]), groups=data["groups"],
                              count_digest=sha256(encode(data["counts"])).hexdigest(),
                              class_count_digests={c: sha256(encode(n)).hexdigest() for c, n in data["classes"].items()})
        for row, words in data["targets"]:
            budget()
            ratios = prefix_ratios(words, model, weights, audit)
            novelty, gains = [w not in data["counts"] for w in words], []
            for k, novel in enumerate(novelty):
                e = (ratios["edit"][k+1]-ratios["edit"][k])/LN2
                c = (ratios["copy"][k+1]-ratios["copy"][k])/LN2
                values = [e, e-c, c]
                gains.append(values)
                strata["all"][row["group"]].append(values)
                if novel:
                    strata["novel"][row["group"]].append(values)
            a, b = prior.prior.observed_moments(words)
            observed[row["group"]][0] += a
            observed[row["group"]][1] += b
            observed[row["group"]][2] += comb(len(words), 2)
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(novel=novelty, scores=gains, observed=[a, b], word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng = Random(seed+1000+100*fold+draw)
            for row, words in data["targets"]:
                budget()
                component = components[0 if rng.random() < model.probability else 1]
                sample = [component.draw(rng) for _ in words]
                selected = rng.sample(range(len(words)), 2)
                u, proposal = rng.random(), (rng.random(), rng.random(), rng.random())
                for law in LAWS:
                    output = prior.prior.generated(sample, component, weights[law], selected, u, proposal)
                    for k, value in enumerate(prior.prior.observed_moments(output)):
                        cohorts[law][draw][row["group"]][k] += value
                    hashes[law][draw].update(encode([row["source_index"], output]))
        checkpoint(dict(fold=fold, fits=fits[str(fold)], rows=[r for r in rows if r["fold"] == fold],
                        generated_hashes={law: [h.hexdigest() for h in hs] for law, hs in hashes.items()}))
    actual = [fsum(1000*values[k]/values[2] for values in observed.values())/len(observed) for k in range(2)]
    predictions = {}
    for law, draws in cohorts.items():
        rates = [[fsum(1000*groups[g][k]/values[2] for g, values in observed.items())/len(observed)
                  for k in range(2)] for groups in draws]
        predictions[law] = dict(rates=rates, groups=[dict(groups) for groups in draws], hashes=[h.hexdigest() for h in hashes[law]],
                               means=[fsum(r[k] for r in rates)/39 for k in range(2)],
                               low=[min(r[k] for r in rates) for k in range(2)], high=[max(r[k] for r in rates) for k in range(2)])
        p = predictions[law]
        p["calibrated"] = all(p["low"][k] <= actual[k] <= p["high"][k] and abs(actual[k]-p["means"][k]) <= 2 for k in range(2))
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
        ready[view] = prior.prepare(frame, annotations, audit)
    if not all(d[0]["passes"] for d in ready.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(support=d[0]) for v, d in ready.items()})
    views = {v: score_view(*d, audit, 1483000+10000*i, budget, lambda record: checkpoint(dict(view=v, **record)))
             for i, (v, d) in enumerate(ready.items())}
    wins = all(d["summaries"][s][metric]["mean"] > .01 and d["summaries"][s][metric]["low"] > 0
               for d in views.values() for s in ("all", "novel") for metric in ("edit_profile", "edit_copy"))
    calibrated = all(d["predictions"]["edit"]["calibrated"] for d in views.values())
    outcome = "UNRESOLVED"
    if wins:
        outcome = "EDIT_SUPPORTED" if calibrated else "EDIT_PREDICTIVE_ONLY"
    return dict(outcome=outcome, score_criterion=wins, generation_criterion=calibrated, views=views)


def selfcheck(audit):
    class Finite(prior.prior.WordLaw):
        def __init__(self, probabilities):
            self.alphabet = ("a", "b")
            self.probabilities = dict(zip(("aa", "ab", "ba", "bb"), probabilities, strict=True))
            self.diagonal = {}
        def word_log(self, word):
            return log(self.probabilities[word])
        def change(self, word, j, c):
            return self.word_log(word[:j]+c+word[j+1:])-self.word_log(word)
    components = [Finite([.6, .2, .1, .1]), Finite([.1, .1, .2, .6])]
    model = prior.MixtureLaw(components, Fraction(3, 7), audit)
    weights = dict(profile=[1., 0., 0.], copy=[.6, .4, 0.], edit=[.4, .2, .4])
    words = ("aa", "ab", "ba", "bb")
    joints = {law: {} for law in LAWS}
    for seq in product(words, repeat=3):
        bases, _ = component_evidence(seq, model, audit)
        profile = prior.prior.logsum(b[-1] for b in bases)
        ratios = prefix_ratios(seq, model, weights, audit)
        for law in LAWS:
            joints[law][seq] = exp(profile+ratios[law][-1])
        prior.prior.compare(ratios, prefix_ratios(seq, model, weights, not audit))
        assert all(abs(x) < 1e-12 for x in ratios["profile"])
    for law, data in joints.items():
        assert abs(fsum(data.values())-1) < 1e-12
        for j in range(3):
            for word in words:
                assert abs(fsum(p for seq, p in data.items() if seq[j] == word)-exp(model.word_log(word))) < 1e-12
        for seq in data:
            ratios = prefix_ratios(seq, model, weights, audit)[law]
            bases, _ = component_evidence(seq, model, audit)
            for k in (1, 2):
                marginal = fsum(p for other, p in data.items() if other[:k] == seq[:k])
                assert abs(marginal-exp(prior.prior.logsum(b[k] for b in bases)+ratios[k])) < 1e-12
    equal = prior.MixtureLaw([components[0], components[0]], Fraction(3, 7), audit)
    fixture = [["aa", "ab", "aa"], ["aa", "aa"], ["ab", "ba"]]
    vectors = [line_vectors(seq, equal, audit) for seq in fixture]
    for dimensions in (2, 3):
        fitted, certificate = fit(vectors, dimensions)
        old, old_certificate = prior.prior.fit_weights(fixture, components[0], dimensions)
        assert max(abs(a-b) for a, b in zip(fitted, old, strict=True)) < 1e-8
        assert certificate["gap"] <= 1.01e-7 and old_certificate["gap"] <= 1.01e-7
    return prior.selfcheck(audit)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.sources()[phase] and reg["owned_archive_bytes"] == owned_bytes
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: joint profiles, fixed marginals, prefix and optimizer checks passed")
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
        views = {v: {k: d[k] for k in ("support", "summaries", "predictions") if k in d} for v, d in result["views"].items()}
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
