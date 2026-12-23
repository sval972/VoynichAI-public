"""Test whether two-glyph variants add prediction beyond one change."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1286 as mass, E1290 as prior

base, archive, geometry_tools = prior.base, prior.archive, prior.geometry_tools
OUT = 'results/E1299'
EVENTS = ('exact', 'one', 'two')
MODELS = ('both', 'one', 'two', 'exact')
TERMS = {'both': EVENTS, 'one': ('exact', 'one'), 'two': ('exact', 'two'), 'exact': ('exact',)}
CONTRASTS = tuple(combinations(MODELS, 2))


def matched_support(cases, budget):
    hits, groups = Counter(), defaultdict(set)
    for entry, target, _, _, donors in cases:
        budget()
        distances = {prior.prior.inventory.distance(target, d) for d in set(donors)}
        for n, key in enumerate(EVENTS):
            if n in distances:
                hits[key] += 1
                groups[key].add(entry['group'])
    return {key: dict(targets=hits[key], groups=len(groups[key])) for key in EVENTS}


def laws(target, donors, probability, audit):
    weighted = ((d, 1) for d in donors) if audit else Counter(donors).items()
    observed = Counter()
    expected = defaultdict(list)
    for donor, count in weighted:
        distance = prior.prior.inventory.distance(target, donor)
        if distance <= 2:
            observed[EVENTS[distance]] += count
        for key, p in zip(EVENTS, probability(donor), strict=True):
            expected[key].append(count*p)
    totals = {k: fsum(expected[k]) for k in EVENTS}
    n = len(donors)
    assert sum(observed.values()) <= n and fsum(totals.values()) <= n*(1+1e-12)
    scores = {model: log2((n+sum(observed[k] for k in keys))/(n+fsum(totals[k] for k in keys)))
              for model, keys in TERMS.items()}
    return dict(observed={k: observed[k] for k in EVENTS}, expected=totals, scores=scores)


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, cache = [], defaultdict(list), {}, {}
    recurrence = mass.backward if audit else mass.forward
    for entry, target, context, _, donors in cases:
        budget()
        fold, group, n = entry['fold'], entry['group'], entry['length']
        assert group not in fitting[fold]
        if (fold, n) not in kernels:
            kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
        context_id = mass.address.INDEX[context]

        def probability(donor):
            key = fold, context_id, donor
            if key not in cache:
                ids = tuple(mass.address.INDEX[glyph] for glyph in donor)
                masses = recurrence(ids, context_id, kernels[fold, n])
                assert all(p > 0 for p in masses) and fsum(masses) <= 1 + 1e-12
                cache[key] = tuple(float(p) for p in masses)
            return cache[key]

        prediction = laws(target, donors, probability, audit)
        groups[group].append(prediction['scores'])
        rows.append(dict(entry, target=list(target), context=context, **prediction))
    contrasts = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for a, b in CONTRASTS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=data, bootstrap=sampler(data, 1299000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {k: row['bootstrap']['summary'] for k, row in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_TWO_CHANGE_SUPPORT'
    primary = [view['both_one'] for view in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in primary):
        return 'TWO_CHANGES_ADD'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in primary):
        return 'TWO_CHANGES_HURT'
    if all(r['low'] >= -.01 and r['high'] <= .01 for r in primary):
        return 'WITHIN_SINGLE_CHANGE_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    prepared = {}
    phase = 'auditor' if audit else 'producer'
    previous = base.load('data/metadata/E1290_exposure_and_closure.json')[phase]
    combined = base.load('data/metadata/E1291_exposure_and_closure.json')[phase]['summaries']
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        result, cases = prior.prepare(frame, geometry, aged, split, folds, geometry_tools.EXPECTED_LINKS[view], audit, budget)
        assert result['support'] == previous['support'][view]
        hits = matched_support(cases, budget)
        result['support']['observed_matches'] = hits
        result['support']['passes'] &= all(r['targets'] >= 20 and r['groups'] >= 8 for r in hits.values())
        prepared[view] = result, cases, original, aged
    results = {view: row[0] for view, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
            current = summaries[view]['both_exact']
            old = combined[view]['both_exact']
            assert all(abs(current[k]-old[k]) <= 1e-12 for k in ('mean', 'pooled'))
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1299_registration.json')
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
            base.near(result, base.readgz(producer_path), 'two substitutions beyond one')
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
