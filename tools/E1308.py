"""Compare additive and saturating evidence from two attested routes."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1306 as train

base, archive, prior = train.base, train.archive, train.prior
mass, length = prior.mass, prior.length
OUT = 'results/E1308'
REG = 'data/metadata/E1308_registration.json'
ORIGINAL = 'data/metadata/E1306_exposure_and_closure.json'
NAMES = {'bridge': 'additive', 'unbridged': 'single', 'base': 'saturated'}
CONTRASTS = tuple(combinations(NAMES.values(), 2))


def candidate_counts(available, v):
    union = prior.candidate_count(available, v)
    dual = sum(len(a)*len(b) for a, b in combinations(available, 2))
    return union, dual


def prepare(original, pairs, budget):
    selected, work, groups = [], {}, set()
    observed, mutable_groups = Counter(), defaultdict(set)
    for row, key in pairs:
        budget()
        if not row['bridge']:
            continue
        _, _, donor, available = key
        if key not in work:
            work[key] = candidate_counts(available, len(base.UNITS))
        union, dual = work[key]
        assert 0 <= dual <= union == row['bridge_alternatives']
        routes = sum(glyph in available[i] for i, glyph in enumerate(row['target']))
        assert 1 <= routes <= 2
        if 0 < dual < union:
            observed[routes] += 1
            mutable_groups[routes].add(row['group'])
        else:
            assert routes == (2 if dual else 1)
        selected.append((dict(row, routes=routes, dual_alternatives=dual), key))
        groups.add(row['group'])
    candidates = sum(union for union, _ in work.values())
    factors = sum(len(key[2])*union for key, (union, _) in work.items())
    support = dict(original_pairs=len(pairs), pairs=len(selected), groups=len(groups),
                   mutable_single=observed[1], mutable_dual=observed[2],
                   single_groups=len(mutable_groups[1]), dual_groups=len(mutable_groups[2]),
                   distinct_jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(selected) >= 100 and len(groups) >= 10
                   and all(observed[n] >= 15 and len(mutable_groups[n]) >= 6 for n in (1, 2))
                   and candidates <= 2000000 and factors <= 20000000)
    return dict(support=support, original_support=original['support'], excluded=original['excluded'],
                eligible=[row for row, _ in selected]), selected


def dual_flags(words, donor, available, audit):
    if not audit:
        return [sum(glyph in options for glyph, options in zip(word, available, strict=True)) == 2
                for word in words]
    intermediates = {donor[:i]+(glyph,)+donor[i+1:]
                     for i, options in enumerate(available) for glyph in options}
    flags = []
    for word in words:
        i, j = prior.changes(donor, word)
        flags.append(all(word[:k]+(donor[k],)+word[k+1:] in intermediates for k in (i, j)))
    return flags


def probability(donor, available, context, weights, scales, expected_counts, audit):
    v = weights[0].shape[2]
    words = prior.bridge_candidates(donor, available, v, audit)
    flags = np.array(dual_flags(words, donor, available, audit), dtype=bool)
    union, dual = expected_counts
    assert len(words) == union and int(flags.sum()) == dual
    if dual in (0, union):
        return float(dual == union)
    histories = np.column_stack((np.full(union, context), np.full(union, v), words))
    p = np.ones(union)
    indices = range(len(weights)-1, -1, -1) if audit else range(len(weights))
    for i in indices:
        p *= weights[i][tuple(histories[:, i:i+3].T)]/scales[i]
    expected = fsum(p[flags])/fsum(p)
    assert 0 < expected < 1
    return expected


def evaluate(result, pairs, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit)
              for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) | set(aged['fits'][str(f)]['groups'])
               for f in range(5)}
    rows, groups, kernels, scales, cache = [], defaultdict(list), {}, {}, {}
    for row, key in pairs:
        budget()
        fold, context, donor, available = key
        assert row['group'] not in fitting[fold]
        if key not in cache:
            n = len(donor)
            if (fold, n) not in kernels:
                kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
            weights = kernels[fold, n]
            if (fold, n, context) not in scales:
                scales[fold, n, context] = length.length_scales(weights, context, audit)
            counts = row['bridge_alternatives'], row['dual_alternatives']
            cache[key] = probability(donor, available, context, weights, scales[fold, n, context], counts, audit)
        p = cache[key]
        gains = {NAMES[k]: v for k, v in prior.scores(row['routes'] == 2, p).items()}
        groups[row['group']].append(gains)
        rows.append(dict(row, expected_dual=p, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                  for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=values, bootstrap=sampler(values, 1308000+index))
    result.update(scored=rows, contrasts=contrasts, observed_dual=sum(r['routes'] == 2 for r in rows),
                  expected_dual=fsum(r['expected_dual'] for r in rows))
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_ROUTE_SUPPORT'
    mapped = {v: {a+'_'+b: s[NAMES[a]+'_'+NAMES[b]] for a, b in prior.CONTRASTS}
              for v, s in summaries.items()}
    outcome = prior.decide(mapped)
    winner = outcome.split('_')[0].lower()
    return NAMES[winner].upper()+'_ROUTE_ADVANTAGE' if winner in NAMES else outcome


def run(audit, read, budget, old_support):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train.train_tails(frame, audit)
        old, pairs = train.prepare(rows, excluded, budget)
        base.near(old['support'], old_support[view], 'E1306 support')
        result, selected = prepare(old, pairs, budget)
        prepared[view] = result, selected, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths verified')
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

    def take(path):
        budget()
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget, base.load(ORIGINAL)[phase]['support'])
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'route multiplicity')
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = prior.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
