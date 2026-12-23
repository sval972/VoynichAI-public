"""One adjacent versus one anywhere copying pair at common word marginals."""
from collections import defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from math import comb, exp, fsum, log
from pathlib import Path
from random import Random
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1483 as old

prior, pair = old.prior, old.prior.prior
base, archive, encode = prior.base, prior.archive, prior.encode
OUT, REG = "results/E1486", "data/metadata/E1486_registration.json"
CAP, SECONDS = 32*1024**2, 600
ZERO, LN2 = pair.ZERO, pair.LN2
LAWS = ("profile", "anypos", "adjacent")
METRICS = ("adjacent_anypos", "adjacent_profile", "anypos_profile")


def edges(k, graph):
    return comb(k, 2) if graph == "anypos" else max(k-1, 0)


def pair_prefixes(words, component, graph, audit):
    if graph == "anypos":
        return pair.pair_prefixes(words, component)
    result = [(ZERO, ZERO)]
    accum = [ZERO, ZERO]
    for k in range(1, len(words)+1):
        if audit:
            values = [component.pair(words[j-1], words[j]) for j in range(1, k)]
            accum = [pair.logsum(row[side] for row in values) for side in range(2)]
        elif k >= 2:
            values = component.pair(words[k-2], words[k-1])
            accum = [pair.logsum((a, b)) for a, b in zip(accum, values, strict=True)]
        result.append(tuple(accum))
    return result


def evidence(words, model, graph, audit):
    bases, sums = [], []
    for p, component in zip(model.log_priors, model.components, strict=True):
        if audit:
            values = [p+fsum(component.word_log(w) for w in words[:k]) for k in range(len(words)+1)]
        else:
            values = [p]
            for word in words:
                values.append(values[-1]+component.word_log(word))
        bases.append(values)
        sums.append(pair_prefixes(words, component, graph, audit))
    return bases, sums


def line_vectors(words, model, graph, audit):
    bases, sums = evidence(words, model, graph, audit)
    normalizer = pair.logsum(b[-1] for b in bases)
    return [0., *[pair.logsum(b[-1]-normalizer+items[-1][side]-log(edges(len(words), graph))
                             for b, items in zip(bases, sums, strict=True)) for side in range(2)]]


def prefix_ratios(words, model, weights, graph, audit):
    bases, sums = evidence(words, model, graph, audit)
    denominator = edges(len(words), graph)
    result = []
    for k in range(len(words)+1):
        normalizer = pair.logsum(b[k] for b in bases)
        if audit:
            observed = [pair.logsum(b[k]-normalizer+items[k][side]
                                   for b, items in zip(bases, sums, strict=True)) for side in range(2)]
            value = pair.mixture_log(observed, edges(k, graph), denominator, weights)
        else:
            value = pair.logsum(b[k]+pair.mixture_log(items[k], edges(k, graph), denominator, weights)
                                for b, items in zip(bases, sums, strict=True))-normalizer
        result.append(value)
    assert abs(result[0])+abs(result[1]) < 1e-12
    result[0] = result[1] = 0.
    return result


def moments(words):
    a, b = pair.observed_moments(words)
    adjacent = [(x == y, len(x) == len(y) and sum(a != b for a, b in zip(x, y, strict=True)) == 1)
                for x, y in zip(words, words[1:])]
    return [a, b, sum(x[0] for x in adjacent), sum(x[1] for x in adjacent)]


def prepare(frame, annotations, audit):
    support, prepared = prior.prepare(frame, annotations, audit)
    information = []
    for row in frame:
        words = row["line"].split(" ")[1:]
        values = moments(words)
        m = len(words)
        distinguishing = m >= 3 and any(values[k+2]*comb(m, 2) != values[k]*(m-1) for k in range(2))
        if distinguishing:
            information.append(dict(source_index=row["source_index"], group=row["group"], adjacent_events=values[2]+values[3]))
    groups = {r["group"] for r in information if r["adjacent_events"]}
    active = [r for r in information if r["adjacent_events"]]
    locality = dict(distinguishing_lines=len(information), event_bearing_lines=len(active),
                    adjacent_events=sum(r["adjacent_events"] for r in active), groups=len(groups), identities=information)
    locality["passes"] = locality["adjacent_events"] >= 50 and len(active) >= 25 and len(groups) >= 15
    support["locality"] = locality
    support["passes"] &= locality["passes"]
    return support, prepared


def summarize(groups, audit, seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {metric: sampler([dict(group=g, glyphs=len(values),
             gain_bits=0. if abs(fsum(r[i] for r in values)) < len(values)*1e-10 else fsum(r[i] for r in values))
             for g, values in sorted(groups.items())], seed)["summary"] for i, metric in enumerate(METRICS)}


def score_view(support, prepared, audit, seed, budget, checkpoint):
    strata = {s: defaultdict(list) for s in ("all", "novel")}
    rows, fits = [], {}
    observed = defaultdict(lambda: [0, 0, 0, 0, 0, 0])
    cohorts = {law: [defaultdict(lambda: [0, 0, 0, 0]) for _ in range(39)] for law in LAWS}
    hashes = {law: [sha256() for _ in range(39)] for law in LAWS}
    for fold, data in prepared.items():
        budget()
        components = [prior.ProfileLaw(data["counts"], data["classes"][c], sorted(base.ALPHABET), audit) for c in ("A", "B")]
        model = prior.MixtureLaw(components, data["probability"], audit)
        weights, certificates = dict(profile=[1., 0., 0.]), {}
        for graph in ("anypos", "adjacent"):
            vectors = [line_vectors(words, model, graph, audit) for words in data["train"]]
            weights[graph], certificates[graph] = old.fit(vectors, 3)
        fits[str(fold)] = dict(graphs=certificates, prior_A_exact=str(data["probability"]), groups=data["groups"],
                              count_digest=sha256(encode(data["counts"])).hexdigest(),
                              class_count_digests={c: sha256(encode(n)).hexdigest() for c, n in data["classes"].items()})
        for row, words in data["targets"]:
            budget()
            ratios = {g: prefix_ratios(words, model, weights[g], g, audit) for g in ("anypos", "adjacent")}
            novelty, gains = [w not in data["counts"] for w in words], []
            for k, novel in enumerate(novelty):
                a = (ratios["adjacent"][k+1]-ratios["adjacent"][k])/LN2
                b = (ratios["anypos"][k+1]-ratios["anypos"][k])/LN2
                values = [a-b, a, b]
                gains.append(values)
                strata["all"][row["group"]].append(values)
                if novel:
                    strata["novel"][row["group"]].append(values)
            actual = moments(words)
            for k in range(4):
                observed[row["group"]][k] += actual[k]
            observed[row["group"]][4] += comb(len(words), 2)
            observed[row["group"]][5] += len(words)-1
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(novel=novelty, scores=gains, observed=actual, word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng = Random(seed+1000+100*fold+draw)
            for row, words in data["targets"]:
                budget()
                component = components[0 if rng.random() < model.probability else 1]
                sample = [component.draw(rng) for _ in words]
                chosen_any = rng.sample(range(len(words)), 2)
                j = rng.randrange(len(words)-1)
                chosen_adjacent = (j, j+1)
                u, proposal = rng.random(), (rng.random(), rng.random(), rng.random())
                outputs = dict(profile=sample,
                               anypos=pair.generated(sample, component, weights["anypos"], chosen_any, u, proposal),
                               adjacent=pair.generated(sample, component, weights["adjacent"], chosen_adjacent, u, proposal))
                for law, output in outputs.items():
                    for k, value in enumerate(moments(output)):
                        cohorts[law][draw][row["group"]][k] += value
                    hashes[law][draw].update(encode([row["source_index"], output]))
        checkpoint(dict(fold=fold, fits=fits[str(fold)], rows=[r for r in rows if r["fold"] == fold],
                        generated_hashes={law: [h.hexdigest() for h in hs] for law, hs in hashes.items()}))
    actual = [fsum(1000*values[k]/values[4 if k < 2 else 5] for values in observed.values())/len(observed) for k in range(4)]
    predictions = {}
    for law, draws in cohorts.items():
        rates = [[fsum(1000*groups[g][k]/values[4 if k < 2 else 5] for g, values in observed.items())/len(observed)
                  for k in range(4)] for groups in draws]
        predictions[law] = dict(rates=rates, groups=[dict(groups) for groups in draws], hashes=[h.hexdigest() for h in hashes[law]],
                               means=[fsum(r[k] for r in rates)/39 for k in range(4)],
                               low=[min(r[k] for r in rates) for k in range(4)], high=[max(r[k] for r in rates) for k in range(4)])
        p = predictions[law]
        p["calibrated"] = all(p["low"][k] <= actual[k] <= p["high"][k] and abs(actual[k]-p["means"][k]) <= (2 if k < 2 else 5)
                              for k in range(4))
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
    views = {v: score_view(*d, audit, 1486000+10000*i, budget, lambda record: checkpoint(dict(view=v, **record)))
             for i, (v, d) in enumerate(ready.items())}
    wins = all(d["summaries"][s][metric]["mean"] > .01 and d["summaries"][s][metric]["low"] > 0
               for d in views.values() for s in ("all", "novel") for metric in ("adjacent_anypos", "adjacent_profile"))
    calibrated = all(d["predictions"]["adjacent"]["calibrated"] for d in views.values())
    outcome = "UNRESOLVED"
    if wins:
        outcome = "ADJACENT_SUPPORTED" if calibrated else "ADJACENT_PREDICTIVE_ONLY"
    return dict(outcome=outcome, score_criterion=wins, generation_criterion=calibrated, views=views)


def selfcheck(audit):
    class Finite(pair.WordLaw):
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
    weights = [.4, .2, .4]
    words = ("aa", "ab", "ba", "bb")
    for graph in ("anypos", "adjacent"):
        joint = {}
        for seq in product(words, repeat=3):
            bases, _ = evidence(seq, model, graph, audit)
            ratios = prefix_ratios(seq, model, weights, graph, audit)
            other = prefix_ratios(seq, model, weights, graph, not audit)
            assert max(abs(a-b) for a, b in zip(ratios, other, strict=True)) < 1e-12
            joint[seq] = exp(pair.logsum(b[-1] for b in bases)+ratios[-1])
            assert all(abs(x) < 1e-12 for x in prefix_ratios(seq, model, [1., 0., 0.], graph, audit))
            if graph == "anypos":
                assert all(a == b or abs(a-b) < 1e-12 for a, b in zip(line_vectors(seq, model, graph, audit),
                           old.line_vectors(seq, model, audit), strict=True))
                pair.compare(ratios, old.prefix_ratios(seq, model, dict(edit=weights), audit)["edit"])
        assert abs(fsum(joint.values())-1) < 1e-12
        for j in range(3):
            for word in words:
                assert abs(fsum(p for seq, p in joint.items() if seq[j] == word)-exp(model.word_log(word))) < 1e-12
        for prefix in product(words, repeat=2):
            bases, _ = evidence(prefix, model, graph, audit)
            # Prefix of the supplied three-slot law, not a newly supplied two-slot law.
            sums = [pair_prefixes(prefix, c, graph, audit)[-1] for c in components]
            marginal = exp(pair.logsum(b[-1]+pair.mixture_log(items, edges(2, graph), edges(3, graph), weights)
                                      for b, items in zip(bases, sums, strict=True)))
            assert abs(marginal-fsum(p for seq, p in joint.items() if seq[:2] == prefix)) < 1e-12
    for seq in product(words, repeat=2):
        pair.compare(prefix_ratios(seq, model, weights, "anypos", audit), prefix_ratios(seq, model, weights, "adjacent", audit))
        assert all(a == b or abs(a-b) < 1e-12 for a, b in zip(line_vectors(seq, model, "anypos", audit),
                   line_vectors(seq, model, "adjacent", audit), strict=True))
    return dict(finite_sequences=64, normalization=True, word_marginals=True, prefix_integration=True,
                m2_identity=True, zero_copy_limit=True, original_anypos_limit=True)


def require_freeze(commit):
    assert len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    assert head == commit, "Native execution requires the explicit current commit"
    for path in (REG, "tools/E1486.py", "tools/qualify_E1486.py", "experiments/E1486_COPY_LOCALITY_PROTOCOL.md"):
        committed = subprocess.check_output(["git", "show", f"{commit}:{path}"], cwd=ROOT)
        assert sha256(committed).hexdigest() == base.sha(path), "Uncommitted or changed study freeze"


def main(audit, preflight):
    checks = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == prior.sources()[phase] and checks == reg["scientific_checks"]
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: graph laws, marginals, prefix and original-model limits passed")
        return
    assert "--freeze-commit" in sys.argv, "Explicit verified commit required before source access"
    freeze = sys.argv[sys.argv.index("--freeze-commit")+1]
    require_freeze(freeze)
    base.write(f"{OUT}/{phase}_started.json", dict(sources=allowed, freeze_commit=freeze))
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
            assert receipt["freeze_commit"] == freeze
            pair.compare(result, base.readgz(path))
        raw = encode(result)
        assert len(raw)+(ROOT/OUT/f"{phase}_progress.jsonl").stat().st_size < CAP
        output = f"{OUT}/{phase}.json.gz"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        budget()
        views = {v: {k: d[k] for k in ("support", "summaries") if k in d} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], views=views,
                       score_criterion=result.get("score_criterion"), generation_criterion=result.get("generation_criterion"),
                       freeze_commit=freeze, sources_consumed=consumed, outputs={output: base.sha(output)},
                       archive_bytes=len(raw), seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}, {receipt['seconds']:.2f} seconds")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
