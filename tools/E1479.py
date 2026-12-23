"""Score a stationary open-vocabulary copying pair and its recurrence predictions."""
from bisect import bisect_right
from collections import Counter, defaultdict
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
from tools import E1478 as runtime
from tools import E1377 as spelling

base, archive, encode = runtime.base, runtime.archive, runtime.encode
sources = runtime.sources
OUT, REG = "results/E1479", "data/metadata/E1479_registration.json"
CAP, SECONDS = 32*1024**2, 600
START, EOS, ROLE = spelling.prior.START, spelling.prior.EOS, spelling.prior.ROLE
ZERO, LN2 = -float("inf"), log(2)
METRICS = ("edit_iid", "edit_copy", "copy_iid")
LAWS = ("iid", "copy", "edit")


def logsum(values):
    values = list(values)
    top = max(values, default=ZERO)
    return top if top == ZERO else top+log(fsum(exp(x-top) for x in values))


class WordLaw:
    def __init__(self, counts, alphabet, audit):
        self.alphabet, self.audit = tuple(alphabet), audit
        self.model = spelling.language_model(counts, self.alphabet, audit)
        options, ps = self.model.first(ROLE) if audit else self.model.initial(ROLE)
        self.initial = dict(zip(options, ps, strict=True))
        self.rows, self.logs, self.diagonal, self.cdfs = {}, {}, {}, {}

    def row(self, context):
        if context not in self.rows:
            probabilities = self.model.vector(ROLE, context) if self.audit else self.model.row(ROLE, context)
            self.rows[context] = dict(zip(self.model.options, probabilities, strict=True))
        return self.rows[context]

    def factor(self, word, j):
        if j == 0:
            return log(float(self.initial[word[0]]))
        context = (START, word[0]) if j == 1 else tuple(word[j-2:j])
        return log(float(self.row(context)[EOS if j == len(word) else word[j]]))

    def word_log(self, word):
        if word not in self.logs:
            self.logs[word] = fsum(self.factor(word, j) for j in range(len(word)+1))
        return self.logs[word]

    def change(self, word, j, replacement):
        other = word[:j]+replacement+word[j+1:]
        if self.audit:
            return fsum(self.factor(other, k) for k in range(len(other)+1))-self.word_log(word)
        return fsum(self.factor(other, k)-self.factor(word, k) for k in range(j, min(j+3, len(word)+1)))

    def stay(self, word):
        if word not in self.diagonal:
            acceptance = fsum(exp(min(0., self.change(word, j, c)))
                              for j, old in enumerate(word) for c in self.alphabet if c != old)
            p = 1-acceptance/(len(word)*(len(self.alphabet)-1))
            assert -1e-12 <= p <= 1
            self.diagonal[word] = max(0., p)
        return self.diagonal[word]

    def pair(self, a, b):
        if a == b:
            p = self.stay(a)
            return -self.word_log(a), log(p)-self.word_log(a) if p else ZERO
        if len(a) == len(b) and sum(x != y for x, y in zip(a, b, strict=True)) == 1:
            return ZERO, -log(len(a)*(len(self.alphabet)-1))-max(self.word_log(a), self.word_log(b))
        return ZERO, ZERO

    def draw(self, rng):
        word = ""
        for _ in range(129):
            key = (START, START) if not word else (START, word) if len(word) == 1 else tuple(word[-2:])
            if key not in self.cdfs:
                row = self.initial if not word else self.row(key)
                options = tuple(row)
                cumulative, total = [], 0.
                for c in options:
                    total += float(row[c])
                    cumulative.append(total)
                assert abs(total-1) < 1e-12
                cumulative[-1] = 1.
                self.cdfs[key] = options, cumulative
            options, cumulative = self.cdfs[key]
            u = rng.random()
            index = next(i for i, p in enumerate(cumulative) if u < p) if self.audit else bisect_right(cumulative, u)
            c = options[index]
            if c == EOS:
                return word
            assert len(word) < 128, "Generation word cap, preserve partial and stop"
            word += c
        raise AssertionError("Generation word cap")


def pair_prefixes(words, model):
    accum = [ZERO, ZERO]
    result = [(ZERO, ZERO)]
    for j, word in enumerate(words):
        for old in words[:j]:
            pair = model.pair(old, word)
            accum = [logsum((a, b)) for a, b in zip(accum, pair, strict=True)]
        result.append(tuple(accum))
    return result


def mixture_log(pair_sums, observed_pairs, total_pairs, weights):
    if not total_pairs:
        return 0.
    remaining = weights[0]+(weights[1]+weights[2])*(1-observed_pairs/total_pairs)
    terms = [log(remaining)] if remaining else []
    terms.extend(log(w)+s-log(total_pairs) for w, s in zip(weights[1:], pair_sums, strict=True) if w and s != ZERO)
    return logsum(terms)


def fit_weights(lines, model, components):
    vectors = []
    for words in lines:
        sums = pair_prefixes(words, model)[-1]
        denominator = comb(len(words), 2)
        logs = [0., *[s-log(denominator) for s in sums]][:components]
        top = max(logs)
        vectors.append([exp(x-top) for x in logs])
    # One fixed independence pseudo-line is a Dirichlet(2,1,1) MAP term.
    vectors.append([1.]+[0.]*(components-1))
    weights = [1/components]*components
    for iteration in range(1000):
        mixes = [fsum(w*x for w, x in zip(weights, row, strict=True)) for row in vectors]
        gradient = [fsum(row[k]/p for row, p in zip(vectors, mixes, strict=True))/len(vectors) for k in range(components)]
        gap = max(gradient)-1
        if gap <= 1e-7:
            break
        high = max(range(components), key=lambda k: gradient[k])
        low = min((k for k in range(components) if weights[k] > 0), key=lambda k: gradient[k])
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
        raise AssertionError("Mixture optimum certificate not reached")
    assert abs(sum(weights)-1) < 1e-12 and min(weights) >= 0 and weights[0] >= 1/len(vectors)-1e-7
    # Separate evaluation of the directional derivative certifies the concave optimum.
    certified = max(fsum(row[k]/fsum(w*x for w, x in zip(weights, row, strict=True)) for row in vectors)
                    /len(vectors)-1 for k in range(components))
    assert certified <= 1.01e-7
    return (weights+[0.]*(3-components)), dict(gap=certified, lines=len(lines), weights=weights+[0.]*(3-components))


def observed_moments(words):
    repeats = variants = 0
    for a, b in combinations(words, 2):
        repeats += a == b
        variants += len(a) == len(b) and sum(x != y for x, y in zip(a, b, strict=True)) == 1
    return repeats, variants


def generated(words, model, weights, pair, u, proposal):
    a, b = pair
    result = list(words)
    if u < weights[1]:
        result[b] = result[a]
    elif u < weights[1]+weights[2]:
        word = words[a]
        place_u, glyph_u, accept_u = proposal
        j = min(int(place_u*len(word)), len(word)-1)
        choices = [c for c in model.alphabet if c != word[j]]
        c = choices[min(int(glyph_u*len(choices)), len(choices)-1)]
        result[b] = word[:j]+c+word[j+1:] if accept_u < exp(min(0., model.change(word, j, c))) else word
    return result


def summarize(groups, audit, seed):
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result = {}
    for metric in METRICS:
        sample = []
        for group, rows in sorted(groups.items()):
            n = len(rows)
            gain = fsum(row[METRICS.index(metric)] for row in rows)
            sample.append(dict(group=group, glyphs=n, gain_bits=0. if abs(gain) < n*1e-10 else gain))
        result[metric] = sampler(sample, seed)["summary"]
    return result


def view(frame, audit, seed, budget, checkpoint):
    records = [(row, row["line"].split(" ")[1:]) for row in frame]
    total = Counter(w for _, words in records for w in words)
    fitting = {}
    novel_n, novel_groups = 0, set()
    for fold in range(5):
        counts = total-Counter(w for row, words in records if row["fold"] == fold for w in words) if audit else Counter(
            w for row, words in records if row["fold"] != fold for w in words)
        fitting[fold] = counts
        for row, words in records:
            if row["fold"] == fold:
                n = sum(w not in counts for w in words)
                novel_n += n
                if n:
                    novel_groups.add(row["group"])
    support = dict(lines=len(records), words=sum(len(w) for _, w in records), novel_words=novel_n,
                   novel_groups=len(novel_groups), passes=novel_n >= 800 and len(novel_groups) >= 25)
    if not support["passes"]:
        return dict(support=support)
    strata = {s: defaultdict(list) for s in ("all", "novel")}
    rows, fits_meta = [], {}
    observed = defaultdict(lambda: [0, 0, 0])
    cohorts = {law: [defaultdict(lambda: [0, 0]) for _ in range(39)] for law in LAWS}
    cohort_hashes = {law: [sha256() for _ in range(39)] for law in LAWS}
    for fold, counts in fitting.items():
        model = WordLaw(counts, sorted(base.ALPHABET), audit)
        train = [words for row, words in records if row["fold"] != fold]
        copy, copy_meta = fit_weights(train, model, 2)
        edit, edit_meta = fit_weights(train, model, 3)
        weights = dict(iid=[1., 0., 0.], copy=copy, edit=edit)
        fits_meta[str(fold)] = dict(copy=copy_meta, edit=edit_meta, tokens=counts.total(), types=len(counts),
                                    count_digest=sha256(encode(counts)).hexdigest())
        targets = [(row, words) for row, words in records if row["fold"] == fold]
        for row, words in targets:
            budget()
            prefixes = pair_prefixes(words, model)
            gains, novelty = [], [w not in counts for w in words]
            previous = dict.fromkeys(LAWS, 0.)
            for k, sums in enumerate(prefixes[1:], 1):
                current = {law: mixture_log(sums, comb(k, 2), comb(len(words), 2), w) for law, w in weights.items()}
                increments = {law: (current[law]-previous[law])/LN2 for law in LAWS}
                values = [increments["edit"], increments["edit"]-increments["copy"], increments["copy"]]
                gains.append(values)
                strata["all"][row["group"]].append(values)
                if novelty[k-1]:
                    strata["novel"][row["group"]].append(values)
                previous = current
            a, b = observed_moments(words)
            observed[row["group"]][0] += a
            observed[row["group"]][1] += b
            observed[row["group"]][2] += comb(len(words), 2)
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(novel=novelty, scores=gains, observed=[a, b], word_digest=sha256(encode(words)).hexdigest()))
        for draw in range(39):
            rng = Random(seed+1000+fold*100+draw)
            for row, words in targets:
                budget()
                sample = [model.draw(rng) for _ in words]
                pair = rng.sample(range(len(words)), 2)
                u, proposal = rng.random(), (rng.random(), rng.random(), rng.random())
                for law in LAWS:
                    output = generated(sample, model, weights[law], pair, u, proposal)
                    moments = observed_moments(output)
                    for k, value in enumerate(moments):
                        cohorts[law][draw][row["group"]][k] += value
                    cohort_hashes[law][draw].update(encode([row["source_index"], output]))
        checkpoint(dict(fold=fold, fits=fits_meta[str(fold)], rows=[r for r in rows if r["fold"] == fold],
                        generated_hashes={law: [h.hexdigest() for h in hs] for law, hs in cohort_hashes.items()}))
    group_count = len(observed)
    actual = [fsum(1000*counts[k]/counts[2] for counts in observed.values())/group_count for k in range(2)]
    predictions = {}
    for law, draws in cohorts.items():
        rates = [[fsum(1000*groups[g][k]/values[2] for g, values in observed.items())/group_count
                  for k in range(2)] for groups in draws]
        predictions[law] = dict(rates=rates, groups=[dict(groups) for groups in draws],
                               hashes=[h.hexdigest() for h in cohort_hashes[law]],
                               means=[fsum(r[k] for r in rates)/39 for k in range(2)],
                               low=[min(r[k] for r in rates) for k in range(2)],
                               high=[max(r[k] for r in rates) for k in range(2)])
        p = predictions[law]
        p["calibrated"] = all(p["low"][k] <= actual[k] <= p["high"][k] and abs(actual[k]-p["means"][k]) <= 2 for k in range(2))
    return dict(support=support, rows=sorted(rows, key=lambda r: r["source_index"]), fits=fits_meta,
                summaries={s: summarize(g, audit, seed) for s, g in strata.items()},
                observed=dict(rates=actual, groups=dict(observed)), predictions=predictions)


def evaluate(read, audit, budget, checkpoint):
    split = base.load("data/metadata/folio_split.json")
    folds = base.load("data/metadata/E005_development_folds.json")["folds"]
    views = {}
    for i, v in enumerate(base.VIEWS):
        frame = read(f"results/E1165/v1/{v}/frame.json.gz")
        base.validate_frame(frame, split, folds, base.ALPHABET)
        views[v] = view(frame, audit, 1479000+i*10000, budget, lambda data: checkpoint(dict(view=v, **data)))
    if not all(v["support"]["passes"] for v in views.values()):
        return dict(views=views, outcome="UNASSESSABLE_SUPPORT")
    wins = all(d["summaries"][s][k]["mean"] > .01 and d["summaries"][s][k]["low"] > 0
               for d in views.values() for s in ("all", "novel") for k in ("edit_iid", "edit_copy"))
    calibrated = all(d["predictions"]["edit"]["calibrated"] for d in views.values())
    return dict(views=views, outcome="EDIT_SUPPORTED" if wins and calibrated else "UNRESOLVED",
                score_criterion=wins, generation_criterion=calibrated)


def selfcheck(audit):
    alphabet = ("a", "b")
    model = WordLaw(Counter(aa=4, ab=2, ba=1, bb=3), alphabet, audit)
    words = ["".join(w) for w in product(alphabet, repeat=2)]
    for a in words:
        off = fsum(exp(-log(2)+min(0., model.word_log(b)-model.word_log(a))) for b in words
                   if sum(x != y for x, y in zip(a, b, strict=True)) == 1)
        assert abs(model.stay(a)+off-1) < 1e-12
        for b in words:
            assert model.pair(a, b) == model.pair(b, a)
    # Sum a finite conditioned-length law, checking normalization and marginals.
    masses = {w: exp(model.word_log(w)) for w in words}
    total = fsum(masses.values())
    probs = {w: p/total for w, p in masses.items()}
    weights = [.4, .2, .4]
    density, marginal = 0., Counter()
    for line in product(words, repeat=3):
        factors = []
        for a, b in combinations(line, 2):
            exact, mh = model.pair(a, b)
            factors.append((exp(exact)*total if exact != ZERO else 0., exp(mh)*total if mh != ZERO else 0.))
        ratio = weights[0]+sum(weights[k+1]*fsum(f[k] for f in factors)/3 for k in range(2))
        p = ratio
        for w in line:
            p *= probs[w]
        density += p
        marginal[line[0]] += p
    assert abs(density-1) < 1e-12 and all(abs(marginal[w]-probs[w]) < 1e-12 for w in words)
    line = ["aa", "ab", "aa"]
    prefixes = pair_prefixes(line, model)
    scores = [mixture_log(sums, comb(k, 2), 3, weights) for k, sums in enumerate(prefixes)]
    assert scores[0] == scores[1] == 0.
    assert abs(fsum(scores[i+1]-scores[i] for i in range(3))-scores[-1]) < 1e-12
    for components in (2, 3):
        fitted, certificate = fit_weights([line, ["aa", "aa"], ["ab", "ba"]], model, components)
        assert fitted[0] > 0 and certificate["gap"] <= 1.01e-7
    alternate = WordLaw(Counter(aa=4, ab=2, ba=1, bb=3), alphabet, not audit)
    for w in words:
        assert abs(model.stay(w)-alternate.stay(w)) < 1e-12
    a_rng, b_rng = Random(1479), Random(1479)
    assert [model.draw(a_rng) for _ in range(100)] == [alternate.draw(b_rng) for _ in range(100)]
    rows = [dict(source_index=i, locus="x"*152, page="p"*16, group="g"*16, fold=i % 5,
                 novel=[False]*63, scores=[[.123456789012345]*3]*63, observed=[63, 63], word_digest="a"*64) for i in range(1700)]
    raw = encode(dict(views={v: dict(rows=rows) for v in base.VIEWS}))
    assert 2*len(raw)+1024**2 < CAP
    assert json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == json.loads(raw)
    return len(raw)


def compare(a, b, path="root"):
    if isinstance(a, dict):
        assert isinstance(b, dict) and a.keys() == b.keys(), path
        for key in a:
            compare(a[key], b[key], path+"."+str(key))
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            compare(x, y, path+f"[{i}]")
    elif isinstance(a, float):
        tolerance = 1e-5 if ".fits." in path else 2e-7 if ".scores" in path else 1e-8
        assert isinstance(b, (float, int)) and abs(a-b) <= tolerance, (path, a, b)
    else:
        assert a == b, (path, a, b)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == sources()[phase] and reg["owned_archive_bytes"] == owned_bytes
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: stationary pairs, conditional prefixes, fit certificates and {owned_bytes:,}-byte envelope passed")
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
                assert progress.tell()+len(raw)+1 < CAP
                progress.write(raw.decode()+"\n")
                progress.flush()
            def read(path):
                budget()
                assert path in allowed and path not in consumed
                journal.write(json.dumps(dict(path=path, digest=allowed[path]))+"\n")
                journal.flush()
                consumed.append(path)
                return json.loads(archive.read_once(path, allowed[path], cap=runtime.CAP))
            result = evaluate(read, audit, budget, checkpoint)
        assert set(consumed) == set(allowed)
        if audit:
            path = f"{OUT}/producer.json.gz"
            receipt = base.load(f"{OUT}/producer_complete.json")
            assert receipt["status"] == "COMPLETE" and receipt["outputs"] == {path: base.sha(path)}
            compare(result, base.readgz(path))
        raw = encode(result)
        assert len(raw)+(ROOT/OUT/f"{phase}_progress.jsonl").stat().st_size < CAP
        output = f"{OUT}/{phase}.json.gz"
        with (ROOT/output).open("xb") as handle:
            handle.write(gzip.compress(raw, mtime=0))
        budget()
        summaries = {v: {k: d[k] for k in ("support", "summaries", "predictions") if k in d} for v, d in result["views"].items()}
        receipt = dict(status="AUDIT_PASS" if audit else "COMPLETE", outcome=result["outcome"], summaries=summaries,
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
