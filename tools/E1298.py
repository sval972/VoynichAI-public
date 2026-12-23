"""Compare first and last single-change cues in older-page donor pools."""

from collections import Counter, defaultdict
import json
from math import fsum, log2, prod
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1286 as mass, E1290 as prior

base, archive, geometry_tools = prior.base, prior.archive, prior.geometry_tools
OUT = 'results/E1298'
EVENTS = ('exact', 'first', 'last')
CONTRASTS = (('first', 'last'), ('first', 'exact'), ('last', 'exact'))


def length_scales(weights, context, audit):
    """Return factors' divisors whose product is the supplied length mass."""
    d, _, v = weights[0].shape
    scales = np.empty(len(weights))
    if audit:
        state = np.ones((d, d))
        for i in range(len(weights)-1, -1, -1):
            updated = np.einsum('ijk,jk->ij', weights[i], state[:, :v])
            scales[i] = updated.max()
            state = updated/scales[i]
        scales[-1] *= state[context, v]
    else:
        state = np.zeros((d, d))
        state[context, v] = 1.
        for i, factor in enumerate(weights):
            updated = np.einsum('ij,ijk->jk', state, factor)
            scales[i] = updated.max()
            state[:, :v] = updated/scales[i]
            state[:, v] = 0.
        scales[-1] *= state.sum()
    assert np.all(scales > 0)
    return scales


def edge_masses(donor, context, weights, scales, audit):
    n = len(donor)
    v = weights[0].shape[2]
    assert n >= 3
    first = np.asarray([i for i in range(v) if i != donor[0]])
    last = np.asarray([i for i in range(v) if i != donor[-1]])
    if audit:
        words = np.tile(donor, (1+2*(v-1), 1))
        words[1:v, 0] = first
        words[v:, -1] = last
        histories = np.column_stack((np.full(len(words), context), np.full(len(words), v), words))
        values = np.ones(len(words))
        for i, factor in enumerate(weights):
            values *= factor[tuple(histories[:, i:i+3].T)]/scales[i]
        return float(values[0]), fsum(values[1:v]), fsum(values[v:])
    history = (context, v, *donor)
    terms = [float(factor[history[i:i+3]])/scales[i] for i, factor in enumerate(weights)]
    head = ((weights[0][context, v, first]/scales[0])
            * (weights[1][v, first, donor[1]]/scales[1])
            * (weights[2][first, donor[1], donor[2]]/scales[2]))
    tail = weights[-1][donor[-3], donor[-2], last]/scales[-1]
    return prod(terms), prod(terms[3:])*fsum(head), prod(terms[:-1])*fsum(tail)


def event(target, donor, audit):
    if audit:
        changes = [i for i, (a, b) in enumerate(zip(target, donor, strict=True)) if a != b]
        return {(): 'exact', (0,): 'first', (len(donor)-1,): 'last'}.get(tuple(changes))
    if target == donor:
        return 'exact'
    if target[1:] == donor[1:]:
        return 'first'
    if target[:-1] == donor[:-1]:
        return 'last'
    return None


def support(cases, audit, budget):
    groups = defaultdict(set)
    counts = Counter()
    for entry, target, _, _, donors in cases:
        budget()
        found = {event(target, d, audit) for d in set(donors)}
        for key in found-{None}:
            groups[key].add(entry['group'])
            counts[key] += 1
    return {k: dict(targets=counts[k], groups=len(groups[k])) for k in EVENTS}


def score(target, donors, probability, audit):
    weighted = ((d, 1) for d in donors) if audit else Counter(donors).items()
    hits = Counter()
    expected = defaultdict(list)
    for donor, count in weighted:
        hits[event(target, donor, audit)] += count
        for key, p in zip(EVENTS, probability(donor), strict=True):
            expected[key].append(count*p)
    totals = {k: fsum(expected[k]) for k in EVENTS}
    n = len(donors)
    logs = {}
    for key in EVENTS:
        added = (key,) if key == 'exact' else ('exact', key)
        logs[key] = log2((n+sum(hits[k] for k in added))/(n+fsum(totals[k] for k in added)))
    return dict(observed={k: hits[k] for k in EVENTS}, expected=totals, logs=logs)


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, normalizers, cache = [], defaultdict(list), {}, {}, {}
    for entry, target, context, _, donors in cases:
        budget()
        fold, group, n = entry['fold'], entry['group'], entry['length']
        assert group not in fitting[fold]
        key = fold, n
        if key not in kernels:
            kernels[key] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
        context_id = mass.address.INDEX[context]
        normalization_key = fold, n, context_id
        if normalization_key not in normalizers:
            normalizers[normalization_key] = length_scales(kernels[key], context_id, audit)

        def probability(donor):
            dkey = fold, context_id, donor
            if dkey not in cache:
                ids = tuple(mass.address.INDEX[glyph] for glyph in donor)
                p = edge_masses(ids, context_id, kernels[key], normalizers[normalization_key], audit)
                assert all(x > 0 for x in p) and fsum(p) <= 1 + 1e-12
                cache[dkey] = p
            return cache[dkey]

        prediction = score(target, donors, probability, audit)
        groups[group].append(prediction['logs'])
        rows.append(dict(entry, context=context, **prediction))
    contrasts = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for a, b in CONTRASTS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=data, bootstrap=sampler(data, 1298000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_EDGE_VARIANT_SUPPORT'
    rows = [r['first_last'] for r in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in rows):
        return 'FIRST_ADVANTAGE'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in rows):
        return 'LAST_ADVANTAGE'
    if all(r['low'] >= -.01 and r['high'] <= .01 for r in rows):
        return 'WITHIN_EDGE_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    old = base.load('data/metadata/E1290_exposure_and_closure.json')[phase]['support']
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prior.prepare(frame, geometry, aged, split, folds, geometry_tools.EXPECTED_LINKS[view], audit, budget)
        assert result['support'] == old[view]
        matches = support(cases, audit, budget)
        result['support']['observed_matches'] = matches
        result['support']['passes'] &= all(matches[k]['targets'] >= 20 and matches[k]['groups'] >= 8
                                          for k in ('first', 'last'))
        prepared[view] = result, cases, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1298_registration.json')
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
            base.near(result, base.readgz(producer_path), 'earlier page first versus last variants')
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
