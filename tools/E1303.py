"""Condition on a generic neighbor before testing an attested bridge."""

from collections import Counter, defaultdict
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1300 as prior

base, archive, mass = prior.base, prior.archive, prior.mass
OUT = 'results/E1303'


def neighbor_union(donor, pool, v, audit):
    words = set()
    for word in pool:
        changed = prior.changes(donor, word)
        d = len(changed)
        if not 1 <= d <= 3:
            continue
        if audit:
            for j, glyph in enumerate(word):
                residual = d-int(glyph != donor[j])
                words.update(word[:j]+(g,)+word[j+1:] for g in range(v)
                             if g != glyph and residual+int(g != donor[j]) == 2)
        elif d == 1:
            for j in range(len(donor)):
                if j != changed[0]:
                    words.update(word[:j]+(g,)+word[j+1:] for g in range(v) if g != donor[j])
        elif d == 2:
            for j in changed:
                words.update(word[:j]+(g,)+word[j+1:] for g in range(v) if g not in (word[j], donor[j]))
        else:
            for j in changed:
                words.add(word[:j]+(donor[j],)+word[j+1:])
    return words


def is_bridge(word, anchors):
    return any(g in available for g, available in zip(word, anchors, strict=True))


def prepare(old, pairs, cases, audit, budget):
    by_target = {}
    pools = {}
    for entry, _, _, _, words in cases:
        key = id(words)
        if key not in pools:
            pools[key] = tuple(sorted({tuple(mass.address.INDEX[g] for g in w) for w in words}))
        by_target[entry['source_index'], entry['word_index']] = pools[key]
    work, selected, groups = {}, [], set()
    counts, mutable_groups = Counter(), defaultdict(set)
    for row, prior_job in pairs:
        budget()
        target = tuple(row['target'])
        fold, context, donor, anchors = prior_job
        pool = by_target[row['source_index'], row['word_index']]
        generic = any(len(prior.changes(target, word)) == 1 for word in pool)
        if not generic:
            assert not row['bridge']
            counts['NO_NEIGHBOR'] += 1
            continue
        assert is_bridge(target, anchors) == row['bridge']
        key = fold, context, donor, pool
        if key not in work:
            candidates = neighbor_union(donor, pool, len(base.UNITS), audit)
            count = len(candidates)
            bridge_count = sum(is_bridge(w, anchors) for w in candidates)
            assert count > 0 and bridge_count == row['bridge_alternatives']
            work[key] = count, bridge_count
        count, bridge_count = work[key]
        assert 0 < count <= row['shell']
        if 0 < bridge_count < count:
            counts[row['bridge']] += 1
            mutable_groups[row['bridge']].add(row['group'])
        else:
            assert row['bridge'] == (bridge_count == count)
        groups.add(row['group'])
        selected.append((dict(row, neighbor_alternatives=count), key, anchors))
    candidates = sum(n for n, _ in work.values())
    factors = sum(len(key[2])*n for key, (n, _) in work.items())
    support = dict(original_pairs=len(pairs), pairs=len(selected), groups=len(groups),
                   no_neighbor=counts['NO_NEIGHBOR'], mutable_bridged=counts[True],
                   mutable_unbridged=counts[False], bridged_groups=len(mutable_groups[True]),
                   unbridged_groups=len(mutable_groups[False]), jobs=len(work), candidates=candidates, factors=factors,
                   passes=len(selected) >= 100 and len(groups) >= 15
                   and all(counts[b] >= 20 and len(mutable_groups[b]) >= 8 for b in (True, False))
                   and candidates <= 6000000 and factors <= 35000000)
    return dict(support=support, excluded=old['excluded'], eligible=[r for r, _, _ in selected]), selected


def probability(words, anchors, context, weights, scales):
    v = weights[0].shape[2]
    flags = np.asarray([is_bridge(w, anchors) for w in words], dtype=bool)
    if not flags.any():
        return 0.
    if flags.all():
        return 1.
    histories = np.column_stack((np.full(len(words), context), np.full(len(words), v), words))
    p = np.ones(len(words))
    for i, factor in enumerate(weights):
        p *= factor[tuple(histories[:, i:i+3].T)]/scales[i]
    expected = fsum(p[flags])/fsum(p)
    assert 0 < expected < 1
    return expected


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
            words = sorted(neighbor_union(donor, pool, len(base.UNITS), audit))
            assert len(words) == row['neighbor_alternatives'] and tuple(row['target']) in words
            cache[key] = probability(words, anchors, context, weights, scales[skey])
        p = cache[key]
        gains = prior.scores(row['bridge'], p)
        groups[row['group']].append(gains)
        rows.append(dict(row, expected=p, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in prior.CONTRASTS:
        values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                  for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=values, bootstrap=sampler(values, 1303000+index))
    result.update(scored=rows, contrasts=contrasts, observed_bridges=sum(r['bridge'] for r in rows),
                  expected_bridges=fsum(r['expected'] for r in rows))
    return {k: row['bootstrap']['summary'] for k, row in contrasts.items()}


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    studies = ('E1290', 'E1299', 'E1300')
    saved = {s: base.load(f'data/metadata/{s}_exposure_and_closure.json')[phase]['support'] for s in studies}
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prior.prior.prepare(frame, geometry, aged, split, folds,
                                            prior.geometry_tools.EXPECTED_LINKS[view], audit, budget)
        assert result['support'] == saved['E1290'][view]
        old, pairs = prior.prepare(result, cases, saved['E1299'][view]['observed_matches']['two'], budget)
        assert old['support'] == saved['E1300'][view]
        result, subset = prepare(old, pairs, cases, audit, budget)
        prepared[view] = result, subset, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    outcome = prior.decide(summaries) if summaries else 'UNASSESSABLE_NEIGHBOR_BRIDGE_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1303_registration.json')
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
            base.near(result, base.readgz(producer_path), 'bridge beyond generic neighbor')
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
