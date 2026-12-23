"""Measure context weighting of same-shape recurrence donors."""

from collections import Counter, defaultdict
from fractions import Fraction
from math import fsum, log
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1342 as prior
from tools.E1336 import mix_target

base, archive = prior.base, prior.archive
ALPHABET, IDENTITY = prior.prior.ALPHABET, prior.prior.IDENTITY
OUT = "results/E1343"
REG = "data/metadata/E1343_registration.json"
CONTRASTS = (("same", "pool"), ("same", "opposite"), ("opposite", "pool"),
             ("same", "base"), ("pool", "base"))


def prepare(frame, audit):
    lines, excluded = [], []
    for line in frame:
        ident = {key: line[key] for key in IDENTITY}
        if line["group"] in base.EXCLUDED_GROUPS:
            excluded.append(dict(ident, reason="EXTERNAL_A2_FIT_GROUP"))
            continue
        words = [base.segment(w, audit) for w in line["line"].split(" ")]
        if any(w is None for w in words):
            excluded.append(dict(ident, reason="UNSUPPORTED_UNIT_IN_LINE"))
            continue
        lines.append(dict(ident, words=[tuple(w) for w in words]))
    return lines, excluded


def events(word, flag):
    n = len(word)
    for i, (a, b) in enumerate(zip(word, word[1:]), 1):
        yield (a, flag, min(n, 3), i == 1, i == n-1), b


def train(lines, audit):
    per_fold = [Counter() for _ in range(5)]
    for line in lines:
        words = line["words"]
        for prev, word in zip(words, words[1:]):
            per_fold[line["fold"]].update(events(word, prev[-1] == "y"))
    whole = sum(per_fold, Counter())
    result = []
    for f, excluded in enumerate(per_fold):
        counts = whole-excluded if audit else sum((c for i, c in enumerate(per_fold) if i != f), Counter())
        totals = Counter()
        for (ctx, char), count in counts.items():
            assert char in ALPHABET
            totals[ctx] += count
        result.append((counts, totals))
    return result


def word_log(word, flag, model, audit):
    counts, totals = model
    terms = []
    for ctx, b in events(word, flag):
        n, d = 2*counts[ctx, b]+1, 2*totals[ctx]+len(ALPHABET)
        terms.append(log(float(Fraction(n, d))) if audit else log(n)-log(d))
    return fsum(terms)


def donor_counts(pool, flag, audit):
    if not pool:
        return {}, {}, {}
    if audit:
        raw = Counter(w for w, _ in pool)
        matched = Counter(w for w, y in pool if y == flag)
        missed = raw-matched
        return raw, raw+matched, raw+missed
    weighted = [Counter() for _ in range(3)]
    for word, y in pool:
        for counter, weight in zip(weighted, (1, 1+int(y == flag), 1+int(y != flag)), strict=True):
            counter[word] += weight
    return tuple(weighted)


def opportunity(words, audit):
    by_shape = defaultdict(list)
    for i in range(1, len(words)):
        w = words[i]
        flag = words[i-1][-1] == "y"
        shape = len(w), w[0]
        if audit:
            donors = [(words[j], words[j-1][-1] == "y")
                      for j in range(1, i) if (len(words[j]), words[j][0]) == shape]
        else:
            donors = by_shape[shape]
        yield i, flag, donors
        if not audit:
            by_shape[shape].append((w, flag))


def assess(frame, audit, budget):
    lines, excluded = prepare(frame, audit)
    ledger, primary = [], []
    for row in lines:
        budget()
        words = row["words"]
        for i, flag, donors in opportunity(words, audit):
            w = words[i]
            counters = donor_counts(donors, flag, audit)
            totals = [sum(c.values()) for c in counters]
            varying = any(counters[0][x]*totals[1] != counters[1][x]*totals[0] for x in counters[0])
            counts = [c.get(w, 0) for c in counters]
            target = {key: row[key] for key in IDENTITY}
            target.update(word_index=i, length=len(w), first_glyph=w[0], pool_size=len(donors),
                          cue=flag, totals=totals, hits=counts, primary=varying)
            ledger.append(target)
            if varying:
                primary.append((target, w))
    groups = len({r["group"] for r, _ in primary})
    support = dict(targets=len(ledger), pools=sum(r["pool_size"] > 0 for r in ledger),
                   primary=len(primary), groups=groups, primary_hits=sum(r["hits"][0] > 0 for r, _ in primary),
                   passes=len(primary) >= 100 and groups >= 15)
    return dict(ledger=ledger, excluded_lines=excluded, support=support), lines, primary


def evaluate(result, lines, primary, audit, seed, budget):
    models = train(lines, audit)
    groups, scored = defaultdict(list), []
    for target, w in primary:
        budget()
        b = word_log(w, target["cue"], models[target["fold"]], audit)
        probs = {"base": b}
        for model, n, d in zip(("pool", "same", "opposite"), target["hits"], target["totals"], strict=True):
            probs[model] = mix_target(b, Fraction(n, d), audit)
        gains = {a+"_"+b: (probs[a]-probs[b])/log(2) for a, b in CONTRASTS}
        groups[target["group"]].append(gains)
        scored.append(dict(source_index=target["source_index"], word_index=target["word_index"],
                           log_probabilities=probs, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    result["scored"] = scored
    result["contrasts"] = {}
    for a, b in CONTRASTS:
        key = a+"_"+b
        data = [dict(group=g, glyphs=len(rows), gain_bits=fsum(r[key] for r in rows))
                for g, rows in sorted(groups.items())]
        result["contrasts"][key] = sampler(data, seed)
    return {key: item["summary"] for key, item in result["contrasts"].items()}


def decision(summaries):
    if not summaries:
        return "UNASSESSABLE_DONOR_CONTEXT"
    if all(s[k]["mean"] > .005 and s[k]["low"] > 0
           for s in summaries.values() for k in ("same_pool", "same_opposite")):
        return "SAME_CONTEXT_DONOR_ADVANTAGE"
    if all(s["opposite_pool"]["mean"] > .005 and s["opposite_pool"]["low"] > 0
           and s["same_opposite"]["mean"] < -.005 and s["same_opposite"]["high"] < 0
           for s in summaries.values()):
        return "OPPOSITE_CONTEXT_DONOR_ADVANTAGE"
    if all(s["same_pool"]["low"] >= -.005 and s["same_pool"]["high"] <= .005
           for s in summaries.values()):
        return "SAME_CONTEXT_GAIN_WITHIN_MARGIN"
    return "UNRESOLVED"


def run(audit, read, budget):
    prepared = {v: assess(read(v), audit, budget) for v in base.VIEWS}
    results = {v: pack[0] for v, pack in prepared.items()}
    summaries = {}
    if all(r["support"]["passes"] for r in results.values()):
        for i, (v, pack) in enumerate(prepared.items()):
            summaries[v] = evaluate(*pack, audit, 1343000+i, budget)
    return dict(outcome=decision(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'context donor weighting')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = prior.prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
