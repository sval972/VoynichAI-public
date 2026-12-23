"""Score attested intermediates within the exact two-change shell."""

from collections import Counter, defaultdict
from itertools import chain, combinations, product
import json
from math import comb, fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1286 as mass, E1290 as prior, E1298 as length

base, archive, geometry_tools = prior.base, prior.archive, prior.geometry_tools
OUT = 'results/E1300'
MODELS = ('bridge', 'unbridged', 'base')
CONTRASTS = tuple(combinations(MODELS, 2))


def changes(a, b):
    return [i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y]


def anchors(donor, pool):
    by_position = [set() for _ in donor]
    for word in pool:
        positions = changes(donor, word)
        if len(positions) == 1:
            i, = positions
            by_position[i].add(word[i])
    return tuple(tuple(sorted(glyphs)) for glyphs in by_position)


def bridge_candidates(donor, available, v, audit):
    replacement = [tuple(g for g in range(v) if g != glyph) for glyph in donor]
    if audit:
        words = []
        for i, j in combinations(range(len(donor)), 2):
            if not available[i] and not available[j]:
                continue
            remaining = tuple(g for g in replacement[i] if g not in available[i])
            for first, second in chain(product(available[i], replacement[j]), product(remaining, available[j])):
                word = list(donor)
                word[i], word[j] = first, second
                words.append(tuple(word))
        assert len(words) == len(set(words))
        return sorted(words)
    words = set()
    for i, choices in enumerate(available):
        for glyph in choices:
            mid = list(donor)
            mid[i] = glyph
            for j, options in enumerate(replacement):
                if j != i:
                    words.update(tuple(mid[:j]+[other]+mid[j+1:]) for other in options)
    return sorted(words)


def candidate_count(available, v):
    width = v-1
    return sum(len(a)*width+(width-len(a))*len(b) for a, b in combinations(available, 2))


def prepare(result, cases, expected, budget):
    pairs, groups = [], set()
    mutable_groups, mutable_counts = defaultdict(set), Counter()
    work, pool_cache = {}, {}
    hit_targets, hit_groups = 0, set()
    v = len(base.UNITS)
    for entry, word, context, _, pool_words in cases:
        budget()
        if id(pool_words) not in pool_cache:
            pool_cache[id(pool_words)] = tuple(sorted({tuple(mass.address.INDEX[g] for g in w)
                                                       for w in pool_words}))
        pool = pool_cache[id(pool_words)]
        target = tuple(mass.address.INDEX[g] for g in word)
        context_id = mass.address.INDEX[context]
        group, fold, n = (entry[k] for k in ('group', 'fold', 'length'))
        matched = [d for d in pool if len(changes(d, target)) == 2]
        if matched:
            hit_targets += 1
            hit_groups.add(group)
        for donor in matched:
            available = anchors(donor, pool)
            key = fold, context_id, donor, available
            shell = comb(n, 2)*(v-1)**2
            if key not in work:
                work[key] = candidate_count(available, v)
            count = work[key]
            observed = any(target[i] in available[i] for i in changes(donor, target))
            assert 0 <= count <= shell
            if 0 < count < shell:
                mutable_groups[observed].add(group)
                mutable_counts[observed] += 1
            else:
                assert observed == (count == shell)
            groups.add(group)
            row = dict(entry, donor=list(donor), target=list(target), context=context_id,
                       bridge=observed, bridge_alternatives=count, shell=shell)
            pairs.append((row, key))
    assert (hit_targets, len(hit_groups)) == (expected['targets'], expected['groups'])
    candidates = sum(work.values())
    factors = sum(len(key[2])*count for key, count in work.items())
    support = dict(targets=hit_targets, pairs=len(pairs), groups=len(groups),
                   mutable_bridged=mutable_counts[True], mutable_unbridged=mutable_counts[False],
                   bridged_groups=len(mutable_groups[True]), unbridged_groups=len(mutable_groups[False]),
                   distinct_jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(pairs) >= 100 and len(groups) >= 15
                   and all(mutable_counts[b] >= 20 and len(mutable_groups[b]) >= 8 for b in (True, False))
                   and candidates <= 2000000 and factors <= 20000000)
    return dict(support=support, old_support=result['support'], excluded=result['excluded'],
                eligible=[r for r, _ in pairs]), pairs


def bridge_probability(donor, available, context, weights, scales, audit):
    v = weights[0].shape[2]
    bridged = bridge_candidates(donor, available, v, audit)
    assert len(bridged) == candidate_count(available, v)
    if not bridged:
        return 0.
    histories = np.column_stack((np.full(len(bridged), context), np.full(len(bridged), v), bridged))
    probs = np.ones(len(bridged))
    for i, factor in enumerate(weights):
        probs *= factor[tuple(histories[:, i:i+3].T)]/scales[i]
    recurrence = mass.backward if audit else mass.forward
    two = recurrence(donor, context, weights)[2]
    assert two > 0
    p = fsum(probs)/two
    assert 0 < p <= 1+1e-12
    return min(float(p), 1.)


def scores(observed, p):
    return dict(bridge=log2((1+observed)/(1+p)), unbridged=log2((2-observed)/(2-p)), base=0.)


def evaluate(result, pairs, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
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
            skey = fold, n, context
            if skey not in scales:
                scales[skey] = length.length_scales(weights, context, audit)
            cache[key] = bridge_probability(donor, available, context, weights, scales[skey], audit)
        p = cache[key]
        logps = scores(row['bridge'], p)
        groups[row['group']].append(logps)
        rows.append(dict(row, expected=p, logs=logps))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                  for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=values, bootstrap=sampler(values, 1300000+index))
    result.update(scored=rows, contrasts=contrasts, observed_bridges=sum(r['bridge'] for r in rows),
                  expected_bridges=fsum(r['expected'] for r in rows))
    return {k: row['bootstrap']['summary'] for k, row in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_INTERMEDIATE_SUPPORT'

    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            row = s[a+'_'+b]
            return row['mean'] > .01 and row['low'] > 0
        row = s[b+'_'+a]
        return row['mean'] < -.01 and row['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_INTERMEDIATE_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    old, recent = [base.load(f'data/metadata/{s}_exposure_and_closure.json')[phase]['support']
                   for s in ('E1290', 'E1299')]
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prior.prepare(frame, geometry, aged, split, folds, geometry_tools.EXPECTED_LINKS[view], audit, budget)
        assert result['support'] == old[view]
        result, pairs = prepare(result, cases, recent[view]['observed_matches']['two'], budget)
        prepared[view] = result, pairs, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1300_registration.json')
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
            base.near(result, base.readgz(producer_path), 'attested two-change intermediate')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = geometry_tools.receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
