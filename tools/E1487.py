"""Calibrated remote-prefix sign reuse in a complete stopped-word law."""
from bisect import bisect_right
from collections import Counter, defaultdict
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

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as prior
from tools.E1389 import calibrate

pair, base, archive, encode = prior.prior, prior.base, prior.archive, prior.encode
OUT, REG = "results/E1487", "data/metadata/E1487_registration.json"
CAP, SECONDS = 64*1024**2, 600
LN2 = pair.LN2
LAWS = ("base", "reuse", "avoid")
STRENGTH = dict(base=1., reuse=2., avoid=.5)
METRICS = ("reuse_base", "avoid_base", "reuse_avoid")


def histories(words, audit):
    for word in words:
        if audit:
            for j in range(3, len(word)):
                yield tuple(word[j-2:j]), "".join(sorted(set(word[:j-2]))), word[j]
        else:
            remote = set()
            for j in range(3, len(word)):
                remote.add(word[j-3])
                yield tuple(word[j-2:j]), "".join(sorted(remote)), word[j]


def prepare(frame, annotations, audit):
    support, prepared = prior.prepare(frame, annotations, audit)
    inventory = [(r["group"], r["fold"], annotations[r["group"]], context, remote, target)
                 for r in frame for context, remote, target in histories(r["line"].split(" ")[1:], audit)]
    all_counts = Counter((label, context, remote) for _, _, label, context, remote, _ in inventory if label in ("A", "B"))
    eligible_events, revisits, groups, revisit_groups = 0, 0, set(), set()
    eligibility = {}
    for fold, data in prepared.items():
        fitting = [e for e in inventory if e[1] != fold and e[2] in ("A", "B")]
        counts = all_counts-Counter((e[2], e[3], e[4]) for e in inventory if e[1] == fold and e[2] in ("A", "B")) if audit else Counter(
            (e[2], e[3], e[4]) for e in fitting)
        tables = {label: defaultdict(Counter) for label in ("A", "B")}
        owners = {label: defaultdict(set) for label in ("A", "B")}
        for (label, context, remote), n in counts.items():
            tables[label][context][remote] = n
        for group, _, label, context, _, _ in fitting:
            owners[label][context].add(group)
        available = [{context for context, rows in tables[label].items()
                      if rows.total() >= 20 and len(rows) >= 2 and len(owners[label][context]) >= 3} for label in ("A", "B")]
        common = sorted(available[0] & available[1])
        data["histories"] = {label: {context: tables[label][context] for context in common} for label in ("A", "B")}
        data["history_groups"] = {label: {context: sorted(owners[label][context]) for context in common} for label in ("A", "B")}
        eligibility[str(fold)] = [list(context) for context in common]
        for group, own, _, context, remote, target in inventory:
            if own == fold and context in common:
                eligible_events += 1
                groups.add(group)
                if target in remote:
                    revisits += 1
                    revisit_groups.add(group)
    memory = dict(total_remote_emissions=len(inventory), eligible_emissions=eligible_events, groups=len(groups),
                  revisits=revisits, revisit_groups=len(revisit_groups), contexts_by_fold=eligibility)
    memory["passes"] = eligible_events >= 500 and len(groups) >= 20 and revisits >= 25 and len(revisit_groups) >= 8
    support["memory"] = memory
    support["passes"] &= memory["passes"]
    return support, prepared


def calibrate_context(component, context, counts, strength, audit):
    letters = component.alphabet
    row = component.row(context)
    stop = float(row[pair.EOS])
    right = np.array([float(row[c]) for c in letters])/(1-stop)
    assert abs(right.sum()-1) < 1e-12
    remotes = sorted(counts)
    left = np.array([counts[r] for r in remotes], dtype=float)
    left /= left.sum()
    features = np.array([[strength if c in remote else 1. for c in letters] for remote in remotes])
    seed = right*features
    fitted = calibrate(seed, left, right, audit)
    bias = fitted[0]/seed[0]
    bias /= exp(float(np.log(bias).mean()))
    reconstructed = seed*bias
    reconstructed /= reconstructed.sum(axis=1)[:, None]
    error = float(np.max(np.abs((left @ reconstructed)/right-1)))
    assert error < 2e-11 and np.max(np.abs(reconstructed-fitted)) < 1e-10 and np.all(bias > 0)
    return bias, dict(exposures=counts.total(), patterns=len(counts), conditional_mean_relative_error=error,
                      masks_and_counts=[[r, counts[r]] for r in remotes], bias=bias.tolist())


class MemoryLaw:
    def __init__(self, component, biases, strength, audit):
        self.component, self.biases, self.strength, self.audit = component, biases, strength, audit
        self.alphabet, self.initial = component.alphabet, component.initial
        self.index = {c: i for i, c in enumerate(self.alphabet)}
        self.logs, self.rows, self.cdfs = {}, {}, {}
        self.bits = {c: 1 << i for i, c in enumerate(self.alphabet)}

    def distribution(self, context, mask, active):
        key = (context, mask if active else -1)
        if key not in self.rows:
            original = self.component.row(context)
            stop = float(original[pair.EOS])
            glyphs = np.array([float(original[c]) for c in self.alphabet])
            if active and context in self.biases:
                glyphs = glyphs*self.biases[context]*np.array([self.strength if mask & self.bits[c] else 1. for c in self.alphabet])
                glyphs *= (1-stop)/glyphs.sum()
            probabilities = [*glyphs.tolist(), stop]
            assert min(probabilities) > 0 and abs(fsum(probabilities)-1) < 1e-12
            self.rows[key] = probabilities
        return self.rows[key]

    def prefix_row(self, prefix):
        assert prefix
        context = (pair.START, prefix[0]) if len(prefix) == 1 else tuple(prefix[-2:])
        mask = 0
        for c in prefix[:-2]:
            mask |= self.bits[c]
        return self.distribution(context, mask, len(prefix) >= 3)

    def word_log(self, word):
        if word not in self.logs:
            if self.audit:
                terms = [log(float(self.initial[word[0]]))]
                terms += [log(self.prefix_row(word[:j])[self.index[word[j]]]) for j in range(1, len(word))]
                terms.append(log(self.prefix_row(word)[-1]))
            else:
                terms = [log(float(self.initial[word[0]]))]
                mask = 0
                for j in range(1, len(word)):
                    if j >= 3:
                        mask |= self.bits[word[j-3]]
                    context = (pair.START, word[0]) if j == 1 else tuple(word[j-2:j])
                    terms.append(log(self.distribution(context, mask, j >= 3)[self.index[word[j]]]))
                context = (pair.START, word[0]) if len(word) == 1 else tuple(word[-2:])
                terms.append(log(float(self.component.row(context)[pair.EOS])))
            self.logs[word] = fsum(terms)
        return self.logs[word]

    def choose(self, options, probabilities, rng, key):
        if key not in self.cdfs:
            cumulative, total = [], 0.
            for p in probabilities:
                total += float(p)
                cumulative.append(total)
            assert abs(total-1) < 1e-12
            cumulative[-1] = 1.
            self.cdfs[key] = cumulative
        u = rng.random()
        cumulative = self.cdfs[key]
        index = next(i for i, p in enumerate(cumulative) if u < p) if self.audit else bisect_right(cumulative, u)
        return options[index]

    def draw(self, rng):
        word = self.choose(self.alphabet, [self.initial[c] for c in self.alphabet], rng, "INITIAL")
        mask = 0
        for _ in range(128):
            j = len(word)
            if j >= 3:
                mask |= self.bits[word[j-3]]
            context = (pair.START, word) if j == 1 else tuple(word[-2:])
            active = j >= 3 and context in self.biases
            key = context, mask if active else -1
            probabilities = self.distribution(context, mask, active)
            c = self.choose((*self.alphabet, pair.EOS), probabilities, rng, key)
            if c == pair.EOS:
                return word
            assert len(word) < 128, "Generation word cap, preserve partial and stop"
            word += c
        raise AssertionError("Generation word cap")


def prefixes(words, components, log_priors, audit):
    result = [0.]
    if audit:
        for k in range(1, len(words)+1):
            result.append(pair.logsum(p+fsum(c.word_log(w) for w in words[:k])
                                     for p, c in zip(log_priors, components, strict=True)))
    else:
        posterior, total = list(log_priors), 0.
        for word in words:
            terms = [p+c.word_log(word) for p, c in zip(posterior, components, strict=True)]
            mass = pair.logsum(terms)
            total += mass
            result.append(total)
            posterior = [x-mass for x in terms]
    return result


def moments(words):
    repeats, variants = pair.observed_moments(words)
    revisits = sum(target in remote for _, remote, target in histories(words, False))
    return [repeats, variants, revisits, sum(map(len, words))]


def summarize(groups, audit, seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    return {metric: sampler([dict(group=g, glyphs=len(values),
             gain_bits=0. if abs(fsum(r[i] for r in values)) < len(values)*1e-10 else fsum(r[i] for r in values))
             for g, values in sorted(groups.items())], seed)["summary"] for i, metric in enumerate(METRICS)}


def score_view(support, prepared, audit, seed, budget, checkpoint):
    strata = {s: defaultdict(list) for s in ("all", "novel")}
    rows, fits = [], {}
    observed = defaultdict(lambda: [0, 0, 0, 0, 0])
    cohorts = {law: [defaultdict(lambda: [0, 0, 0, 0]) for _ in range(39)] for law in LAWS}
    hashes = {law: [sha256() for _ in range(39)] for law in LAWS}
    for fold, data in prepared.items():
        budget()
        original = [prior.ProfileLaw(data["counts"], data["classes"][c], sorted(base.ALPHABET), audit) for c in ("A", "B")]
        prior_model = prior.MixtureLaw(original, data["probability"], audit)
        laws, certificates = {law: [] for law in LAWS}, {}
        for label, component in zip(("A", "B"), original, strict=True):
            budget()
            eps = min(float(component.row(context)[pair.EOS]) for context in
                      [(pair.START, c) for c in component.alphabet]+list(product(component.alphabet, repeat=2)))
            assert eps > 0
            certificates[label] = dict(minimum_stop=eps, contexts={})
            for law in LAWS:
                biases = {}
                for context, counts in data["histories"][label].items():
                    if law == "base":
                        continue
                    bias, certificate = calibrate_context(component, context, counts, STRENGTH[law], audit)
                    biases[context] = bias
                    certificates[label]["contexts"].setdefault("".join(context), {})[law] = certificate | dict(
                        groups=data["history_groups"][label][context])
                laws[law].append(MemoryLaw(component, biases, STRENGTH[law], audit))
        fits[str(fold)] = dict(calibration=certificates, prior_A_exact=str(data["probability"]), groups=data["groups"],
                              count_digest=sha256(encode(data["counts"])).hexdigest(),
                              class_count_digests={c: sha256(encode(n)).hexdigest() for c, n in data["classes"].items()})
        for row, words in data["targets"]:
            budget()
            ps = {law: prefixes(words, cs, prior_model.log_priors, audit) for law, cs in laws.items()}
            novelty, gains = [w not in data["counts"] for w in words], []
            for k, novel in enumerate(novelty):
                r = ((ps["reuse"][k+1]-ps["reuse"][k])-(ps["base"][k+1]-ps["base"][k]))/LN2
                a = ((ps["avoid"][k+1]-ps["avoid"][k])-(ps["base"][k+1]-ps["base"][k]))/LN2
                values = [r, a, r-a]
                gains.append(values)
                strata["all"][row["group"]].append(values)
                if novel:
                    strata["novel"][row["group"]].append(values)
            actual = moments(words)
            for k, value in enumerate(actual):
                observed[row["group"]][k] += value
            observed[row["group"]][4] += comb(len(words), 2)
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(novel=novelty, scores=gains, observed=actual, word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng = Random(seed+1000+100*fold+draw)
            for row, words in data["targets"]:
                budget()
                z = 0 if rng.random() < prior_model.probability else 1
                seeds = [rng.getrandbits(64) for _ in words]
                for law in LAWS:
                    output = [laws[law][z].draw(Random(s)) for s in seeds]
                    for k, value in enumerate(moments(output)):
                        cohorts[law][draw][row["group"]][k] += value
                    hashes[law][draw].update(encode([row["source_index"], output]))
        checkpoint(dict(fold=fold, fits=fits[str(fold)], rows=[r for r in rows if r["fold"] == fold],
                        generated_hashes={law: [h.hexdigest() for h in hs] for law, hs in hashes.items()}))
    actual = [fsum(1000*values[k]/values[4 if k < 2 else 3] for values in observed.values())/len(observed) for k in range(3)]
    predictions = {}
    for law, draws in cohorts.items():
        rates = [[fsum(1000*groups[g][k]/(values[4] if k < 2 else groups[g][3]) for g, values in observed.items())/len(observed)
                  for k in range(3)] for groups in draws]
        predictions[law] = dict(rates=rates, groups=[dict(groups) for groups in draws], hashes=[h.hexdigest() for h in hashes[law]],
                               means=[fsum(r[k] for r in rates)/39 for k in range(3)],
                               low=[min(r[k] for r in rates) for k in range(3)], high=[max(r[k] for r in rates) for k in range(3)])
        p = predictions[law]
        p["calibrated"] = all(p["low"][k] <= actual[k] <= p["high"][k] and abs(actual[k]-p["means"][k]) <= (2 if k < 2 else 5)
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
    views = {v: score_view(*d, audit, 1487000+10000*i, budget, lambda record: checkpoint(dict(view=v, **record)))
             for i, (v, d) in enumerate(ready.items())}
    def positive(metric, sign=1):
        return all(sign*d["summaries"][s][metric]["mean"] > .01 and
                   sign*d["summaries"][s][metric]["low" if sign == 1 else "high"] > 0
                   for d in views.values() for s in ("all", "novel"))
    winner = None
    if positive("reuse_base") and positive("reuse_avoid"):
        winner = "reuse"
    elif positive("avoid_base") and positive("reuse_avoid", -1):
        winner = "avoid"
    elif positive("reuse_base", -1) and positive("avoid_base", -1):
        winner = "base"
    calibrated = winner is not None and all(d["predictions"][winner]["calibrated"] for d in views.values())
    outcome = "UNRESOLVED" if winner is None else winner.upper()+("_SUPPORTED" if calibrated else "_PREDICTIVE_ONLY")
    return dict(outcome=outcome, score_criterion=winner is not None, generation_criterion=calibrated, winner=winner, views=views)


def selfcheck(audit):
    class Toy(pair.WordLaw):
        def __init__(self):
            self.alphabet = ("a", "b")
            self.initial = dict(a=.3, b=.7)
            self.logs, self.diagonal, self.cdfs = {}, {}, {}
        def row(self, _):
            return dict(a=.24, b=.36, **{pair.EOS: .4})
    toy = Toy()
    counts = Counter(a=3, b=4, ab=2)
    fitted = {}
    for law in LAWS:
        biases = {}
        for context in product(toy.alphabet, repeat=2):
            bias, certificate = calibrate_context(toy, context, counts, STRENGTH[law], audit)
            other, _ = calibrate_context(toy, context, counts, STRENGTH[law], not audit)
            assert np.max(np.abs(bias-other)) < 1e-10
            biases[context] = bias
        fitted[law] = MemoryLaw(toy, biases, STRENGTH[law], audit)
        mass = fsum(exp(fitted[law].word_log("".join(w))) for n in range(1, 11) for w in product(toy.alphabet, repeat=n))
        assert abs(mass-(1-.6**10)) < 1e-12
        for prefix in ("a", "ba", "aaa", "baa", "abaa"):
            row = fitted[law].prefix_row(prefix)
            assert abs(fsum(row)-1) < 1e-12 and row[-1] == .4
    for word in ("a", "aaa", "aababa", "bbbaab"):
        assert abs(fitted["base"].word_log(word)-toy.word_log(word)) < 1e-12
    assert fitted["reuse"].prefix_row("aaa")[0] > fitted["base"].prefix_row("aaa")[0]
    assert fitted["avoid"].prefix_row("aaa")[0] < fitted["base"].prefix_row("aaa")[0]
    assert list(histories(["ababa"], False)) == list(histories(["ababa"], True))
    return dict(conditional_row_means=True, word_mass_and_geometric_tail=True, fixed_stops=True,
                no_memory_limit=True, opposed_memory_controls=True, prefix_only_history=True)


def require_freeze(commit):
    assert len(commit) == 40 and all(c in "0123456789abcdef" for c in commit)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    assert head == commit, "Native execution requires the explicit current commit"
    for path in (REG, "tools/E1487.py", "tools/qualify_E1487.py", "experiments/E1487_INTERNAL_SIGN_MEMORY_PROTOCOL.md"):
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
        print(f"{phase}: calibrated emissions, complete word law and stopping checks passed")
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
