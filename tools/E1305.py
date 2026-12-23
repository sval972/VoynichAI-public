"""Predict fresh spellings from earlier one-change neighborhood support."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1300 as prior

base, archive, mass = prior.base, prior.archive, prior.mass
OUT = 'results/E1305'
MODELS = ('support', 'count', 'base')
CONTRASTS = tuple(combinations(MODELS, 2))


def neighborhood(pool, v, audit):
    types = Counter(pool)
    if audit:
        masked = defaultdict(Counter)
        for word, n in types.items():
            for i, glyph in enumerate(word):
                masked[i, word[:i]+word[i+1:]][glyph] += n
        candidates = set()
        for (i, rest), glyphs in masked.items():
            candidates.update(rest[:i]+(g,)+rest[i:] for g in range(v) if g not in glyphs)
        return {w: sum(sum(masked.get((i, w[:i]+w[i+1:]), {}).values()) for i in range(len(w)))
                for w in candidates if w not in types}
    counts = Counter()
    for word, n in types.items():
        for i, glyph in enumerate(word):
            for g in range(v):
                if g != glyph:
                    alternative = word[:i]+(g,)+word[i+1:]
                    if alternative not in types:
                        counts[alternative] += n
    return dict(counts)


def prepare(old, cases, exact_targets, audit, budget):
    pool_ids, coverage, work = {}, {}, {}
    selected = []
    groups, variable_groups = set(), set()
    category_groups = defaultdict(set)
    counts = Counter()
    for row, target, context, _, earlier in cases:
        budget()
        if id(earlier) not in pool_ids:
            pool_ids[id(earlier)] = tuple(sorted(tuple(mass.address.INDEX[g] for g in w) for w in earlier))
        pool = pool_ids[id(earlier)]
        word = tuple(mass.address.INDEX[g] for g in target)
        if word in pool:
            counts['EXACT_REPEAT'] += 1
            continue
        group, fold, n = (row[k] for k in ('group', 'fold', 'length'))
        ctx = mass.address.INDEX[context]
        if pool not in coverage:
            candidates = neighborhood(pool, len(base.UNITS), audit)
            coverage[pool] = len(candidates), len(set(candidates.values())) > 1
        size, variable = coverage[pool]
        hits = sum(len(prior.changes(word, d)) == 1 for d in pool)
        key = fold, ctx, pool
        work[key] = (len(set(pool))+size, n)
        counts[bool(hits)] += 1
        groups.add(group)
        category_groups[bool(hits)].add(group)
        if variable:
            counts['VARIABLE'] += 1
            variable_groups.add(group)
        entry = dict(row, context=ctx, target=list(word), hits=hits, neighbors=size, variable=variable)
        selected.append((entry, key))
    assert counts['EXACT_REPEAT'] == exact_targets
    candidates = sum(c for c, _ in work.values())
    factors = sum(c*n for c, n in work.values())
    support = dict(original_cases=len(cases), excluded_exact=counts['EXACT_REPEAT'],
                   targets=len(selected), groups=len(groups), neighbor=counts[True], nonneighbor=counts[False],
                   neighbor_groups=len(category_groups[True]), nonneighbor_groups=len(category_groups[False]),
                   variable=counts['VARIABLE'], variable_groups=len(variable_groups),
                   jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(selected) >= 100 and len(groups) >= 15
                   and all(counts[b] >= 30 and len(category_groups[b]) >= 8 for b in (True, False))
                   and counts['VARIABLE'] >= 60 and len(variable_groups) >= 10
                   and candidates <= 4000000 and factors <= 25000000)
    return dict(support=support, excluded=old['excluded'], eligible=[r for r, _ in selected]), selected


def word_masses(words, context, weights, scales):
    v = weights[0].shape[2]
    histories = np.column_stack((np.full(len(words), context), np.full(len(words), v), words))
    probabilities = np.ones(len(words))
    for i, factor in enumerate(weights):
        probabilities *= factor[tuple(histories[:, i:i+3].T)]/scales[i]
    return probabilities


def normalizers(pool, candidates, context, weights, scales):
    exact = fsum(word_masses(sorted(set(pool)), context, weights, scales))
    assert 0 < exact < 1
    if not candidates:
        return dict(exact=exact, neighbor=0., weighted_inside=0.)
    words = sorted(candidates)
    probs = word_masses(words, context, weights, scales)
    neighbor_mass = fsum(probs)
    neighbor = neighbor_mass/(1-exact)
    assert 0 < neighbor <= 1+1e-12
    inside = fsum(p*(candidates[w]/len(pool)) for w, p in zip(words, probs, strict=True))/neighbor_mass
    return dict(exact=exact, neighbor=min(neighbor, 1.), weighted_inside=inside)


def score(hits, pool_size, norm):
    support = log2((1+bool(hits))/(1+norm['neighbor']))
    count = support + (log2((1+hits/pool_size)/(1+norm['weighted_inside'])) if hits else 0.)
    return dict(support=support, count=count, base=0.)


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, scales, cache = [], defaultdict(list), {}, {}, {}
    for row, key in cases:
        budget()
        fold, ctx, pool = key
        assert row['group'] not in fitting[fold]
        if key not in cache:
            n = row['length']
            if (fold, n) not in kernels:
                kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
            weights = kernels[fold, n]
            skey = fold, n, ctx
            if skey not in scales:
                scales[skey] = prior.length.length_scales(weights, ctx, audit)
            candidates = neighborhood(pool, len(base.UNITS), audit)
            assert len(candidates) == row['neighbors'] and candidates.get(tuple(row['target']), 0) == row['hits']
            cache[key] = normalizers(pool, candidates, ctx, weights, scales[skey])
        norm = cache[key]
        gains = score(row['hits'], len(pool), norm)
        groups[row['group']].append(gains)
        rows.append(dict(row, expected=norm, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                  for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=values, bootstrap=sampler(values, 1305000+index))
    result.update(scored=rows, contrasts=contrasts, observed_neighbors=sum(bool(r['hits']) for r in rows),
                  expected_neighbors=fsum(r['expected']['neighbor'] for r in rows))
    return {k: row['bootstrap']['summary'] for k, row in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_FRESH_NEIGHBOR_SUPPORT'

    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            row = s[a+'_'+b]
            return row['mean'] > .01 and row['low'] > 0
        row = s[b+'_'+a]
        return row['mean'] < -.01 and row['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_FRESH_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    old, recent = [base.load(f'data/metadata/{s}_exposure_and_closure.json')[phase]['support']
                   for s in ('E1290', 'E1291')]
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prior.prior.prepare(frame, geometry, aged, split, folds,
                                            prior.geometry_tools.EXPECTED_LINKS[view], audit, budget)
        assert result['support'] == old[view]
        result, subset = prepare(result, cases, recent[view]['observed_matches']['exact']['targets'], audit, budget)
        prepared[view] = result, subset, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1305_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
    paths |= {f'results/E1190/{phase}/{view}_readiness.json.gz' for view in base.VIEWS}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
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

    def take(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        geometry = take(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
        return frame, original, aged, geometry

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, split, folds, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'fresh spelling neighborhood')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = prior.geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
