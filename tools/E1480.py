"""Compare shared spelling profiles and one copying pair at common word marginals."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb, exp, fsum, log
from pathlib import Path
from random import Random
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1479 as prior
from tools.E1386 import labels

base, archive, encode = prior.base, prior.archive, prior.encode
OUT, REG = "results/E1480", "data/metadata/E1480_registration.json"
META = "results/E1142/v1/metadata_frame.json"
META_HASH = "ffda77b23b38d7e12283004325f73e49f9bec8b07fb2493285919c8a215ad0a0"
CAP, SECONDS = prior.CAP, 600
LN2, ROLE = prior.LN2, prior.ROLE
METRICS = ("profile_pair", "profile_iid", "pair_iid")
LAWS = ("iid", "profile", "pair")


def sources():
    return {phase: paths | {META: META_HASH} for phase, paths in prior.sources().items()}


class ProfileLaw(prior.WordLaw):
    def __init__(self, common, selected, alphabet, audit):
        super().__init__(common, alphabet, audit)
        donor = prior.spelling.language_model(selected, alphabet, audit)
        if audit:
            self.model.two = donor.two
            self.model.rowcache.clear()
            self.model.firstcache.clear()
            options, ps = self.model.first(ROLE)
        else:
            self.model.c2 = donor.c2
            self.model.cache.clear()
            self.model.initialcache.clear()
            options, ps = self.model.initial(ROLE)
        self.initial = dict(zip(options, ps, strict=True))


class MixtureLaw(prior.WordLaw):
    def __init__(self, components, probability, audit):
        self.components, self.probability = components, float(probability)
        self.alphabet, self.audit = components[0].alphabet, audit
        assert self.alphabet == components[1].alphabet and 0 < self.probability < 1
        self.log_priors = log(self.probability), log(1-self.probability)
        self.logs, self.diagonal = {}, {}

    def word_log(self, word):
        if word not in self.logs:
            self.logs[word] = prior.logsum(p+c.word_log(word) for p, c in zip(self.log_priors, self.components, strict=True))
        return self.logs[word]

    def change(self, word, j, replacement):
        if self.audit:
            other = word[:j]+replacement+word[j+1:]
            return self.word_log(other)-self.word_log(word)
        after = prior.logsum(p+c.word_log(word)+c.change(word, j, replacement)
                             for p, c in zip(self.log_priors, self.components, strict=True))
        return after-self.word_log(word)

    def draw(self, rng):
        component = self.components[0 if rng.random() < self.probability else 1]
        return component.draw(rng)


def profile_prefixes(words, model, audit):
    result = [0.]
    if audit:
        for k in range(1, len(words)+1):
            log_density = prior.logsum(p+fsum(c.word_log(w) for w in words[:k])
                                      for p, c in zip(model.log_priors, model.components, strict=True))
            result.append(log_density-fsum(model.word_log(w) for w in words[:k]))
    else:
        posterior = list(model.log_priors)
        ratio = 0.
        for word in words:
            terms = [p+c.word_log(word) for p, c in zip(posterior, model.components, strict=True)]
            normalizer = prior.logsum(terms)
            ratio += normalizer-model.word_log(word)
            result.append(ratio)
            posterior = [p-normalizer for p in terms]
    assert abs(result[1]) < 1e-12
    result[1] = 0.
    return result


def prepare(frame, annotations, audit):
    records = [(row, row["line"].split(" ")[1:]) for row in frame]
    all_counts = Counter(w for _, words in records for w in words)
    prepared, support = {}, dict(lines=len(records), words=sum(len(w) for _, w in records), novel_words=0, novel_groups=0)
    novel_groups = set()
    for fold in range(5):
        train = [(row, words) for row, words in records if row["fold"] != fold]
        targets = [(row, words) for row, words in records if row["fold"] == fold]
        counts = all_counts-Counter(w for r, ws in records if r["fold"] == fold for w in ws) if audit else Counter(
            w for _, words in train for w in words)
        classes, groups, occupied_folds = {}, {}, {}
        for label in ("A", "B"):
            groups[label] = sorted({r["group"] for r, _ in train if annotations[r["group"]] == label})
            occupied_folds[label] = sorted({r["fold"] for r, _ in train if annotations[r["group"]] == label})
            if audit:
                total = Counter(w for r, ws in records if annotations[r["group"]] == label for w in ws)
                held = Counter(w for r, ws in targets if annotations[r["group"]] == label for w in ws)
                classes[label] = total-held
            else:
                classes[label] = Counter(w for r, ws in train if annotations[r["group"]] == label for w in ws)
        readiness = {label: dict(groups=len(groups[label]), folds=len(occupied_folds[label]), words=classes[label].total())
                     for label in ("A", "B")}
        passes = all(r["groups"] >= 5 and r["folds"] >= 3 and r["words"] >= 100 for r in readiness.values())
        probability = Fraction(len(groups["A"])+1, len(groups["A"])+len(groups["B"])+2)
        prepared[fold] = dict(counts=counts, classes=classes, groups=groups, probability=probability,
                              train=[ws for _, ws in train], targets=targets, readiness=readiness, passes=passes)
        for row, words in targets:
            novel = sum(w not in counts for w in words)
            support["novel_words"] += novel
            if novel:
                novel_groups.add(row["group"])
    support.update(novel_groups=len(novel_groups), fitting={str(f): d["readiness"] for f, d in prepared.items()})
    support["passes"] = support["novel_words"] >= 800 and len(novel_groups) >= 25 and all(d["passes"] for d in prepared.values())
    return support, prepared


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
    rows, fits_meta = [], {}
    observed = defaultdict(lambda: [0, 0, 0])
    cohorts = {law: [defaultdict(lambda: [0, 0]) for _ in range(39)] for law in LAWS}
    hashes = {law: [sha256() for _ in range(39)] for law in LAWS}
    for fold, data in prepared.items():
        counts, classes = data["counts"], data["classes"]
        components = [ProfileLaw(counts, classes[label], sorted(base.ALPHABET), audit) for label in ("A", "B")]
        model = MixtureLaw(components, data["probability"], audit)
        weights, certificate = prior.fit_weights(data["train"], model, 3)
        fits_meta[str(fold)] = dict(pair=certificate, prior_A_exact=str(data["probability"]), fitting_groups=data["groups"],
                                    common_count_digest=sha256(encode(counts)).hexdigest(),
                                    class_count_digests={k: sha256(encode(c)).hexdigest() for k, c in classes.items()})
        for row, words in data["targets"]:
            budget()
            pair_sums = prior.pair_prefixes(words, model)
            profile = profile_prefixes(words, model, audit)
            pair = [prior.mixture_log(sums, comb(k, 2), comb(len(words), 2), weights) for k, sums in enumerate(pair_sums)]
            gains, novelty = [], [w not in counts for w in words]
            for k in range(len(words)):
                p, q = (profile[k+1]-profile[k])/LN2, (pair[k+1]-pair[k])/LN2
                values = [p-q, p, q]
                gains.append(values)
                strata["all"][row["group"]].append(values)
                if novelty[k]:
                    strata["novel"][row["group"]].append(values)
            a, b = prior.observed_moments(words)
            observed[row["group"]][0] += a
            observed[row["group"]][1] += b
            observed[row["group"]][2] += comb(len(words), 2)
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(novel=novelty, scores=gains, observed=[a, b], word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng = Random(seed+1000+100*fold+draw)
            for row, words in data["targets"]:
                budget()
                sample = [model.draw(rng) for _ in words]
                selected = rng.sample(range(len(words)), 2)
                u, proposal = rng.random(), (rng.random(), rng.random(), rng.random())
                component = components[0 if rng.random() < model.probability else 1]
                outputs = dict(iid=sample, pair=prior.generated(sample, model, weights, selected, u, proposal),
                               profile=[component.draw(rng) for _ in words])
                for law, output in outputs.items():
                    for k, value in enumerate(prior.observed_moments(output)):
                        cohorts[law][draw][row["group"]][k] += value
                    hashes[law][draw].update(encode([row["source_index"], output]))
        checkpoint(dict(fold=fold, fits=fits_meta[str(fold)], rows=[r for r in rows if r["fold"] == fold],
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
    return dict(support=support, rows=sorted(rows, key=lambda r: r["source_index"]), fits=fits_meta,
                summaries={s: summarize(g, audit, seed) for s, g in strata.items()},
                observed=dict(rates=actual, groups=dict(observed)), predictions=predictions)


def decision(views):
    def wins(metric, sign=1):
        return all(sign*d["summaries"][s][metric]["mean"] > .01 and
                   sign*d["summaries"][s][metric]["low" if sign == 1 else "high"] > 0
                   for d in views.values() for s in ("all", "novel"))
    winner = "unresolved"
    if wins("profile_pair") and wins("profile_iid"):
        winner = "profile"
    elif wins("profile_pair", -1) and wins("pair_iid"):
        winner = "pair"
    if winner != "unresolved":
        calibrated = all(d["predictions"][winner]["calibrated"] for d in views.values())
        outcome = winner.upper()+ ("_SUPPORTED" if calibrated else "_PREDICTIVE_ONLY")
    elif all(-.01 <= d["summaries"][s]["profile_pair"]["low"] and d["summaries"][s]["profile_pair"]["high"] <= .01
             for d in views.values() for s in ("all", "novel")):
        outcome = "SMALL_GAPS"
    else:
        outcome = "UNRESOLVED"
    return dict(outcome=outcome, predictive_winner=winner)


def evaluate(read, audit, budget, checkpoint):
    meta = read(META)
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    ready = {}
    for view in base.VIEWS:
        frame = read(f"results/E1165/v1/{view}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        annotations = labels(meta, view, split, folds)
        keys = ("source_index", "locus", "page", "group", "fold")
        joined = [{k: r[k] for k in keys} for r in meta["joins"] if r["view"] == view]
        assert sorted(joined, key=lambda r: r["source_index"]) == sorted(
            [{k: r[k] for k in keys} for r in frame], key=lambda r: r["source_index"])
        ready[view] = prepare(frame, annotations, audit)
    if not all(d[0]["passes"] for d in ready.values()):
        return dict(outcome="UNASSESSABLE_SUPPORT", views={v: dict(support=d[0]) for v, d in ready.items()})
    views = {v: score_view(*d, audit, 1480000+10000*i, budget, lambda data: checkpoint(dict(view=v, **data)))
             for i, (v, d) in enumerate(ready.items())}
    return dict(views=views, **decision(views))


def selfcheck(audit):
    alphabet = ("a", "b")
    common, a, b = Counter(aa=9, ab=4, ba=3, bb=8), Counter(aa=8, ab=2, ba=1), Counter(ab=2, ba=2, bb=8)
    components = [ProfileLaw(common, c, alphabet, audit) for c in (a, b)]
    lower_keys = ("zero", "one") if audit else ("c0", "c1")
    assert all(getattr(components[0].model, key) == getattr(components[1].model, key) for key in lower_keys)
    for context in ((prior.START, prior.START), (prior.START, "a"), ("a", "b")):
        assert sum(components[0].row(context).values()) == sum(components[1].row(context).values()) == 1
    mix = MixtureLaw(components, Fraction(3, 7), audit)
    line = ["aa", "ab", "bb", "aa"]
    p = profile_prefixes(line, mix, audit)
    prior.compare(p, profile_prefixes(line, mix, not audit))
    alternate = MixtureLaw([ProfileLaw(common, c, alphabet, not audit) for c in (a, b)], Fraction(3, 7), not audit)
    for word in ("a", "aa", "aab", "bbab"):
        for j, old in enumerate(word):
            c = "b" if old == "a" else "a"
            assert abs(mix.change(word, j, c)-alternate.change(word, j, c)) < 1e-12
        assert abs(mix.stay(word)-alternate.stay(word)) < 1e-12
    first_rng, second_rng = Random(1480), Random(1480)
    assert [mix.draw(first_rng) for _ in range(100)] == [alternate.draw(second_rng) for _ in range(100)]
    # A finite complete length-two support permits exhaustive marginal checks.
    class Finite:
        alphabet = ("a", "b")
        def __init__(self, masses):
            self.masses = dict(zip(("aa", "ab", "ba", "bb"), masses, strict=True))
        def word_log(self, word):
            return log(self.masses[word])
        def change(self, word, j, c):
            return self.word_log(word[:j]+c+word[j+1:])-self.word_log(word)
    finite = MixtureLaw([Finite([.6, .2, .1, .1]), Finite([.1, .1, .2, .6])], Fraction(3, 7), audit)
    words = ("aa", "ab", "ba", "bb")
    masses = {w: exp(finite.word_log(w)) for w in words}
    totals, margins = [0., 0.], [[Counter() for _ in range(3)] for _ in range(2)]
    joint = [{}, {}]
    for seq in product(words, repeat=3):
        iid = masses[seq[0]]*masses[seq[1]]*masses[seq[2]]
        profile = profile_prefixes(seq, finite, audit)[-1]
        pair = prior.mixture_log(prior.pair_prefixes(seq, finite)[-1], 3, 3, [.4, .2, .4])
        for k, value in enumerate((profile, pair)):
            probability = iid*exp(value)
            totals[k] += probability
            joint[k][seq] = probability
            for j, word in enumerate(seq):
                margins[k][j][word] += probability
    assert all(abs(p-1) < 1e-12 for p in totals)
    assert all(abs(margins[k][j][w]-masses[w]) < 1e-12 for k in range(2) for j in range(3) for w in words)
    for prefix in product(words, repeat=2):
        profile = profile_prefixes(prefix, finite, audit)[-1]
        pair = prior.mixture_log(prior.pair_prefixes(prefix, finite)[-1], 1, 3, [.4, .2, .4])
        for k, value in enumerate((profile, pair)):
            integrated = fsum(joint[k][(*prefix, w)] for w in words)
            assert abs(integrated-masses[prefix[0]]*masses[prefix[1]]*exp(value)) < 1e-12
    return prior.selfcheck(audit)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and reg["owned_archive_bytes"] == owned_bytes
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: common word marginals, profile integration and pair checks passed")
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
            prior.compare(result, base.readgz(path))
        raw = encode(result)
        assert len(raw)+(ROOT/OUT/f"{phase}_progress.jsonl").stat().st_size < CAP
        output = f"{OUT}/{phase}.json.gz"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        budget()
        summaries = {v: {k: d[k] for k in ("support", "summaries", "predictions") if k in d} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"],
                       predictive_winner=result.get("predictive_winner"), summaries=summaries,
                       sources_consumed=consumed, outputs={output: base.sha(output)}, archive_bytes=len(raw), seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}, {receipt['seconds']:.2f} seconds")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
