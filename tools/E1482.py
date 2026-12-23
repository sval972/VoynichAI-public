"""Separate length-pattern and conditional spelling evidence in profile/pair laws."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, product
import json
from math import comb, exp, fsum, log
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1480 as prior

base, archive, encode = prior.base, prior.archive, prior.encode
OUT, REG = "results/E1482", "data/metadata/E1482_registration.json"
CAP, SECONDS = 64*1024**2, 600
ZERO, LN2 = prior.prior.ZERO, prior.LN2
METRICS = prior.METRICS
SOURCES = prior.sources
PUBLISHED = {"ZL_EVA": [.108638, .129356, .020718], "IT_EVA": [.124954, .138957, .014004]}


def length_masses(component, limit, audit):
    alphabet = component.alphabet
    n = len(alphabet)
    initial = np.array([float(component.initial[c]) for c in alphabet])
    first = [component.row((prior.prior.START, c)) for c in alphabet]
    first_stop = np.array([float(row[prior.prior.EOS]) for row in first])
    first_continue = np.array([[float(row[c]) for c in alphabet] for row in first])
    rows = [[component.row((a, b)) for b in alphabet] for a in alphabet]
    stop = np.array([[float(row[prior.prior.EOS]) for row in group] for group in rows])
    transition = np.array([[[float(row[c]) for c in alphabet] for row in group] for group in rows])
    masses = [0., float(initial @ first_stop)]
    alive = initial[:, None]*first_continue
    for length in range(2, limit+1):
        if audit:
            masses.append(fsum(alive[a, b]*stop[a, b] for a in range(n) for b in range(n)))
            alive = np.array([[fsum(alive[a, b]*transition[a, b, c] for a in range(n))
                               for c in range(n)] for b in range(n)])
        else:
            masses.append(float(np.sum(alive*stop)))
            alive = np.einsum("ab,abc->bc", alive, transition)
    remainder = float(alive.sum())
    assert limit >= 1 and len(masses) == limit+1 and min(masses[1:]) > 0 and remainder >= 0
    assert abs(fsum(masses)+remainder-1) < 1e-9
    return masses, remainder


def conditioned(words, model, weights, component_lengths, audit):
    lengths = list(map(len, words))
    m, denominator = len(words), comb(len(words), 2)
    log_lengths = [[log(table[length]) for length in lengths] for table in component_lengths]
    log_q_lengths = [prior.prior.logsum(p+row[i] for p, row in zip(model.log_priors, log_lengths, strict=True))
                     for i in range(m)]
    shape_terms = [p+fsum(row) for p, row in zip(model.log_priors, log_lengths, strict=True)]
    profile_shape = prior.prior.logsum(shape_terms)-fsum(log_q_lengths)
    shape_edges = {(i, j): -log_q_lengths[j] if lengths[i] == lengths[j] else ZERO for i, j in combinations(range(m), 2)}
    shape_sum = prior.prior.logsum(shape_edges.values())
    shape_pair = prior.prior.mixture_log((shape_sum, shape_sum), denominator, denominator, weights)
    profile = [0.]
    if audit:
        for k in range(1, m+1):
            joint = prior.prior.logsum(p+fsum(c.word_log(w) for w in words[:k])+fsum(row[k:])
                                      for p, c, row in zip(model.log_priors, model.components, log_lengths, strict=True))
            baseline = fsum(model.word_log(w)-log_q_lengths[i] for i, w in enumerate(words[:k]))
            profile.append(joint-prior.prior.logsum(shape_terms)-baseline)
    else:
        posterior = [p-prior.prior.logsum(shape_terms) for p in shape_terms]
        ratio = 0.
        for i, word in enumerate(words):
            terms = [p+c.word_log(word)-row[i] for p, c, row in zip(posterior, model.components, log_lengths, strict=True)]
            normalizer = prior.prior.logsum(terms)
            ratio += normalizer-model.word_log(word)+log_q_lengths[i]
            profile.append(ratio)
            posterior = [x-normalizer for x in terms]
    pair_sums = prior.prior.pair_prefixes(words, model)
    pair = []
    if audit:
        for k in range(m+1):
            terms = []
            for side in range(2):
                terms.append(prior.prior.logsum(model.pair(words[i], words[j])[side] if j < k else shape_edges[i, j]
                                                for i, j in shape_edges))
            pair.append(prior.prior.mixture_log(terms, denominator, denominator, weights)-shape_pair)
    else:
        suffix = [ZERO]*(m+1)
        for k in range(m-1, -1, -1):
            suffix[k] = prior.prior.logsum([suffix[k+1], *[value for (i, j), value in shape_edges.items() if j == k]])
        for k, sums in enumerate(pair_sums):
            terms = [prior.prior.logsum((value, suffix[k])) for value in sums]
            pair.append(prior.prior.mixture_log(terms, denominator, denominator, weights)-shape_pair)
    assert abs(profile[0])+abs(pair[0])+abs(pair[1]) < 1e-12
    shape = [profile_shape-shape_pair, profile_shape, shape_pair]
    return profile, pair, shape, log_q_lengths


def score_view(support, prepared, audit, seed, budget, checkpoint):
    conditional = {s: defaultdict(list) for s in ("all", "novel")}
    full, length_scores = defaultdict(list), defaultdict(list)
    rows, fits = [], {}
    for fold, data in prepared.items():
        budget()
        components = [prior.ProfileLaw(data["counts"], data["classes"][c], sorted(base.ALPHABET), audit) for c in ("A", "B")]
        model = prior.MixtureLaw(components, data["probability"], audit)
        weights, certificate = prior.prior.fit_weights(data["train"], model, 3)
        distributions = [length_masses(c, 64, audit) for c in components]
        tables = [d[0] for d in distributions]
        fits[str(fold)] = dict(pair=certificate, prior_A_exact=str(data["probability"]), groups=data["groups"],
                              count_digest=sha256(encode(data["counts"])).hexdigest(),
                              class_count_digests={c: sha256(encode(n)).hexdigest() for c, n in data["classes"].items()},
                              length_masses=tables, surviving_mass=[d[1] for d in distributions])
        for row, words in data["targets"]:
            budget()
            p, q, shape, _ = conditioned(words, model, weights, tables, audit)
            full_p = prior.profile_prefixes(words, model, audit)
            full_q = [prior.prior.mixture_log(sums, comb(k, 2), comb(len(words), 2), weights)
                      for k, sums in enumerate(prior.prior.pair_prefixes(words, model))]
            gains, old = [], []
            novelty = [w not in data["counts"] for w in words]
            for k, novel in enumerate(novelty):
                a, b = (p[k+1]-p[k])/LN2, (q[k+1]-q[k])/LN2
                values = [a-b, a, b]
                x, y = (full_p[k+1]-full_p[k])/LN2, (full_q[k+1]-full_q[k])/LN2
                previous = [x-y, x, y]
                gains.append(values)
                old.append(previous)
                conditional["all"][row["group"]].append(values)
                if novel:
                    conditional["novel"][row["group"]].append(values)
                full[row["group"]].append(previous)
            shape = [x/LN2 for x in shape]
            length_scores[row["group"]].extend([[x/len(words) for x in shape]]*len(words))
            for metric in range(3):
                assert abs(fsum(r[metric] for r in old)-fsum(r[metric] for r in gains)-shape[metric]) < 1e-8
            rows.append({k: row[k] for k in ("source_index", "locus", "page", "group", "fold")} |
                        dict(lengths=list(map(len, words)), novel=novelty, scores=gains, unconditional_scores=old,
                             length_contrasts=shape, word_digest=sha256(encode(words)).hexdigest()))
        checkpoint(dict(fold=fold, fits=fits[str(fold)], rows=[r for r in rows if r["fold"] == fold]))
    summaries = {s: prior.summarize(groups, audit, seed) for s, groups in conditional.items()}
    summaries.update(unconditional=prior.summarize(full, audit, seed), length=prior.summarize(length_scores, audit, seed))
    for metric in METRICS:
        assert abs(summaries["unconditional"][metric]["mean"]-summaries["length"][metric]["mean"]-summaries["all"][metric]["mean"]) < 1e-9
    return dict(support=support, rows=sorted(rows, key=lambda r: r["source_index"]), fits=fits, summaries=summaries)


def decision(views):
    def wins(metric, sign=1):
        return all(sign*d["summaries"]["all"][metric]["mean"] > .01 and
                   sign*d["summaries"]["all"][metric]["low" if sign == 1 else "high"] > 0 for d in views.values())
    if wins("profile_pair") and wins("profile_iid"):
        return "RESIDUAL_PROFILE_ADVANTAGE"
    if wins("profile_pair", -1) and wins("pair_iid"):
        return "CONDITIONAL_PAIR_ADVANTAGE"
    if all(-.01 <= d["summaries"]["all"]["profile_pair"]["low"] and d["summaries"]["all"]["profile_pair"]["high"] <= .01 for d in views.values()):
        return "SMALL_CONDITIONAL_GAP"
    return "UNRESOLVED"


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
    views = {v: score_view(*d, audit, 1482000+i, budget, lambda record: checkpoint(dict(view=v, **record)))
             for i, (v, d) in enumerate(ready.items())}
    for v, expected in PUBLISHED.items():
        assert all(abs(views[v]["summaries"]["unconditional"][metric]["mean"]-value) < 1e-6
                   for metric, value in zip(METRICS, expected, strict=True))
    return dict(outcome=decision(views), views=views)


def selfcheck(audit):
    counts = Counter(aa=9, ab=4, ba=3, bb=8)
    components = [prior.ProfileLaw(counts, c, ("a", "b"), audit)
                  for c in (Counter(aa=8, ab=2, ba=1), Counter(ab=2, ba=2, bb=8))]
    model = prior.MixtureLaw(components, Fraction(3, 7), audit)
    distributions = [length_masses(c, 6, audit) for c in components]
    for c, (masses, remainder) in zip(components, distributions, strict=True):
        for length in range(1, 6):
            exact = fsum(exp(c.word_log("".join(w))) for w in product(("a", "b"), repeat=length))
            assert abs(exact-masses[length]) < 1e-12
        assert abs(sum(masses)+remainder-1) < 1e-12
    tables, weights = [d[0] for d in distributions], [.4, .2, .4]
    for lengths in ((1, 2, 2), (2, 2, 2), (1, 2, 3)):
        choices = [["".join(w) for w in product(("a", "b"), repeat=length)] for length in lengths]
        joints = [{}, {}]
        prefixes = {}
        for words in product(*choices):
            p, q, shape, log_masses = conditioned(words, model, weights, tables, audit)
            baseline = [model.word_log(w)-mass for w, mass in zip(words, log_masses, strict=True)]
            for k, ratios in enumerate((p, q)):
                joints[k][words] = exp(fsum(baseline)+ratios[-1])
            prefixes[words] = (p, q, baseline)
            full_p = prior.profile_prefixes(words, model, audit)[-1]
            full_q = prior.prior.mixture_log(prior.prior.pair_prefixes(words, model)[-1], 3, 3, weights)
            assert abs(full_p-p[-1]-shape[1]) < 1e-12 and abs(full_q-q[-1]-shape[2]) < 1e-12
            other = conditioned(words, model, weights, tables, not audit)
            prior.prior.compare([p, q, shape], list(other[:3]))
        assert all(abs(fsum(j.values())-1) < 1e-12 for j in joints)
        for words, (p, q, baseline) in prefixes.items():
            for size in (1, 2):
                for k, ratios in enumerate((p, q)):
                    marginal = fsum(value for seq, value in joints[k].items() if seq[:size] == words[:size])
                    assert abs(marginal-exp(fsum(baseline[:size])+ratios[size])) < 1e-12
    raw = encode(dict(rows=[dict(scores=[[.123456789012345]*3]*63, unconditional_scores=[[.123456789012345]*3]*63,
                                source_index=i, lengths=[64]*63, novel=[False]*63) for i in range(3400)]))
    assert 2*len(raw)+1024**2 < CAP
    assert json.loads(gzip.decompress(gzip.compress(raw, mtime=0))) == json.loads(raw)
    return len(raw)


def main(audit, preflight):
    owned_bytes = selfcheck(audit)
    phase = "auditor" if audit else "producer"
    reg = base.load(REG)
    allowed = reg["sources"][phase]
    assert allowed == SOURCES()[phase] and reg["owned_archive_bytes"] == owned_bytes
    assert all(base.sha(p) == h for p, h in reg["bindings"].items())
    if preflight:
        print(f"{phase}: length mass, joint conditioning, prefix and accounting checks passed")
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
                       sources_consumed=consumed, outputs={output: base.sha(output)}, archive_bytes=len(raw), seconds=time.monotonic()-start)
        base.write(f"{OUT}/{phase}_complete.json", receipt)
        print(f"{phase}: {receipt['status']} {receipt['outcome']}, {receipt['seconds']:.2f} seconds")
    except BaseException as error:
        base.write(f"{OUT}/{phase}_original_failure.json", dict(error_type=type(error).__name__, error=str(error),
                   sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == "__main__":
    main("--audit" in sys.argv, "--preflight" in sys.argv)
