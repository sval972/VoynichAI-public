"""Compare generic and donor-linked neighbors on the full shell."""

from collections import Counter, defaultdict
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1300 as prior, E1303 as neighbors

base, archive, mass = prior.base, prior.archive, prior.mass
OUT = 'results/E1304'
MODELS = ('neighbor', 'bridge', 'base')
CONTRASTS = (('neighbor', 'bridge'), ('neighbor', 'base'), ('bridge', 'base'))


def prepare(old, pairs, cases, audit, budget):
    by_target = {}
    pools = {}
    for entry, _, _, _, words in cases:
        key = id(words)
        if key not in pools:
            pools[key] = tuple(sorted({tuple(mass.address.INDEX[g] for g in w) for w in words}))
        by_target[entry['source_index'], entry['word_index']] = pools[key]
    work, selected, groups = {}, [], set()
    counts, generic_groups = Counter(), set()
    for row, prior_job in pairs:
        budget()
        target = tuple(row['target'])
        fold, context, donor, anchors = prior_job
        pool = by_target[row['source_index'], row['word_index']]
        generic = any(len(prior.changes(target, word)) == 1 for word in pool)
        if not generic:
            assert not row['bridge']
            counts['NO_NEIGHBOR'] += 1
        elif not row['bridge']:
            counts['GENERIC_ONLY'] += 1
            generic_groups.add(row['group'])
        assert neighbors.is_bridge(target, anchors) == row['bridge']
        key = fold, context, donor, pool
        if key not in work:
            candidates = neighbors.neighbor_union(donor, pool, len(base.UNITS), audit)
            count = len(candidates)
            bridge_count = sum(neighbors.is_bridge(w, anchors) for w in candidates)
            assert bridge_count == row['bridge_alternatives']
            work[key] = count, bridge_count
        count, _ = work[key]
        assert 0 <= count <= row['shell']
        if not count:
            assert not generic
        groups.add(row['group'])
        selected.append((dict(row, neighbor=generic, neighbor_alternatives=count), key, anchors))
    candidates = sum(n for n, _ in work.values())
    factors = sum(len(key[2])*n for key, (n, _) in work.items())
    support = dict(pairs=len(selected), groups=len(groups), no_neighbor=counts['NO_NEIGHBOR'],
                   generic_only=counts['GENERIC_ONLY'], generic_groups=len(generic_groups),
                   jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(selected) >= 100 and len(groups) >= 15
                   and counts['GENERIC_ONLY'] >= 30 and len(generic_groups) >= 8
                   and candidates <= 6000000 and factors <= 35000000)
    return dict(support=support, excluded=old['excluded'], eligible=[r for r, _, _ in selected]), selected


def probability(words, anchors, donor, context, weights, scales, audit):
    if not words:
        return dict(neighbor=0., bridge=0.)
    v = weights[0].shape[2]
    flags = np.asarray([neighbors.is_bridge(w, anchors) for w in words], dtype=bool)
    histories = np.column_stack((np.full(len(words), context), np.full(len(words), v), words))
    p = np.ones(len(words))
    for i, factor in enumerate(weights):
        p *= factor[tuple(histories[:, i:i+3].T)]/scales[i]
    recurrence = mass.backward if audit else mass.forward
    shell = recurrence(donor, context, weights)[2]
    assert shell > 0
    generic, bridge = fsum(p)/shell, fsum(p[flags])/shell
    assert 0 <= bridge <= generic <= 1+1e-12
    return dict(neighbor=min(generic, 1.), bridge=min(bridge, 1.))


def score(row, probabilities):
    return {k: log2((1+row[k])/(1+p)) for k, p in probabilities.items()} | {'base': 0.}


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, scales, cache = [], defaultdict(list), {}, {}, {}
    for row, key, anchors in cases:
        budget()
        fold, context, donor, pool = key
        assert row['group'] not in fitting[fold]
        if key not in cache:
            n = len(donor)
            if (fold, n) not in kernels:
                kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
            weights = kernels[fold, n]
            skey = fold, n, context
            if skey not in scales:
                scales[skey] = prior.length.length_scales(weights, context, audit)
            words = sorted(neighbors.neighbor_union(donor, pool, len(base.UNITS), audit))
            assert len(words) == row['neighbor_alternatives'] and (tuple(row['target']) in words) == row['neighbor']
            cache[key] = probability(words, anchors, donor, context, weights, scales[skey], audit)
        p = cache[key]
        gains = score(row, p)
        groups[row['group']].append(gains)
        rows.append(dict(row, expected=p, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                  for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=values, bootstrap=sampler(values, 1304000+index))
    result.update(scored=rows, contrasts=contrasts,
                  counts={k: dict(observed=sum(r[k] for r in rows), expected=fsum(r['expected'][k] for r in rows))
                          for k in ('neighbor', 'bridge')})
    return {k: row['bootstrap']['summary'] for k, row in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_NEIGHBOR_COMPARISON_SUPPORT'

    def wins(s, a, b):
        if (a, b) in CONTRASTS:
            row = s[a+'_'+b]
            return row['mean'] > .01 and row['low'] > 0
        row = s[b+'_'+a]
        return row['mean'] < -.01 and row['high'] < 0

    for a in MODELS:
        if all(wins(s, a, b) for s in summaries.values() for b in MODELS if a != b):
            return a.upper()+'_FULL_SHELL_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    studies = ('E1290', 'E1299', 'E1300', 'E1303')
    saved = {s: base.load(f'data/metadata/{s}_exposure_and_closure.json')[phase]['support'] for s in studies}
    old_scores = base.load('data/metadata/E1300_exposure_and_closure.json')[phase]['summaries']
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prior.prior.prepare(frame, geometry, aged, split, folds,
                                            prior.geometry_tools.EXPECTED_LINKS[view], audit, budget)
        assert result['support'] == saved['E1290'][view]
        old, pairs = prior.prepare(result, cases, saved['E1299'][view]['observed_matches']['two'], budget)
        assert old['support'] == saved['E1300'][view]
        result, subset = prepare(old, pairs, cases, audit, budget)
        assert result['support']['pairs'] - result['support']['no_neighbor'] == saved['E1303'][view]['pairs']
        prepared[view] = result, subset, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
            prev = old_scores[view]['bridge_base']
            assert all(abs(prev[k]-summaries[view]['bridge_base'][k]) <= 1e-12 for k in ('mean', 'pooled'))
    outcome = decide(summaries)
    return dict(outcome=outcome, results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1304_registration.json')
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
            base.near(result, base.readgz(producer_path), 'neighbor versus bridge on full shell')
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
