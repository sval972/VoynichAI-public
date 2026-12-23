"""Test intermediate order at matched opportunities around the donor."""

from collections import Counter, defaultdict
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1296 as faces, E1300 as prior

base, archive, mass = prior.base, prior.archive, prior.mass
OUT = 'results/E1301'
SIDES = ('before', 'after')


def order_pools(records, donor):
    first = min(r[0] for r in records if r[-1] == donor)
    before = sorted((r for r in records if r[0] < first), key=lambda r: (-r[0], *r[1:4]))
    after = sorted((r for r in records if r[0] > first), key=lambda r: (r[0], *r[1:4]))
    size = min(len(before), len(after), 48)
    return first, [len(before), len(after)], (before[:size], after[:size])


def prepare(frame, geometry, aged, split, folds, expected_links, support, audit, budget):
    old, cases = prior.prior.prepare(frame, geometry, aged, split, folds, expected_links, audit, budget)
    assert old['support'] == support['E1290']
    check, pairs = prior.prepare(old, cases, support['E1299']['observed_matches']['two'], budget)
    assert check['support'] == support['E1300']
    by_locus, _ = faces.index_words(frame, geometry, audit, budget)
    link = {target: older for _, target, older in old['donor_links']}
    source = {(r['locus'], r['length']): pool for r, _, _, _, pool in cases}
    indexed, work, selected = {}, {}, []
    donor_cache = {}
    groups, distinct_groups, discordant_groups = set(), set(), set()
    counts = Counter()
    for row, previous in pairs:
        budget()
        locus, n, group, fold, context = (row[k] for k in ('locus', 'length', 'group', 'fold', 'context'))
        donor, target = tuple(row['donor']), tuple(row['target'])
        key = locus, n
        if key not in indexed:
            entries = []
            for old_line in link[locus]:
                number = int(old_line.rsplit('.', 1)[1])
                for digest, line, i, word in by_locus[old_line].get(n, ()):
                    entries.append((number, digest, line, i, tuple(mass.address.INDEX[g] for g in word)))
            expected = Counter(tuple(mass.address.INDEX[g] for g in w) for w in source[key])
            assert Counter(r[-1] for r in entries) == expected
            indexed[key] = entries
        if (key, donor) not in donor_cache:
            donor_cache[key, donor] = order_pools(indexed[key], donor)
        first, sizes, pools = donor_cache[key, donor]
        if not min(sizes):
            counts['EMPTY_BEFORE' if not sizes[0] else 'EMPTY_AFTER'] += 1
            continue
        flags, keys, chosen = {}, {}, {}
        changed = prior.changes(donor, target)
        assert len(changed) == 2
        for side, pool in zip(SIDES, pools, strict=True):
            available = prior.anchors(donor, {r[-1] for r in pool})
            assert all(set(a) <= set(b) for a, b in zip(available, previous[3], strict=True))
            job = fold, context, donor, available
            if job not in work:
                work[job] = prior.candidate_count(available, len(base.UNITS))
            flags[side] = any(target[i] in available[i] for i in changed)
            keys[side] = job
            chosen[side] = [[r[2], r[3]] for r in pool]
        groups.add(group)
        counts['ELIGIBLE'] += 1
        if keys['before'] != keys['after']:
            counts['DIFFERENT'] += 1
            distinct_groups.add(group)
        if flags['before'] != flags['after']:
            counts['DISCORDANT'] += 1
            discordant_groups.add(group)
        selected.append((dict(row, first_donor_line=first, pool_sizes=sizes, matched_size=len(pools[0]),
                              ordered_flags=flags, ordered_donors=chosen), keys))
    candidates = sum(work.values())
    factors = sum(len(key[2])*n for key, n in work.items())
    available = dict(original_pairs=len(pairs), pairs=len(selected), groups=len(groups), different=counts['DIFFERENT'],
                     different_groups=len(distinct_groups), discordant=counts['DISCORDANT'],
                     discordant_groups=len(discordant_groups), dispositions=dict(counts),
                     jobs=len(work), candidates=candidates, factors=factors,
                     passes=len(selected) >= 100 and len(groups) >= 12
                     and counts['DIFFERENT'] >= 60 and len(distinct_groups) >= 10
                     and counts['DISCORDANT'] >= 30 and len(discordant_groups) >= 8
                     and candidates <= 2000000 and factors <= 20000000)
    return dict(support=available, excluded=old['excluded'], eligible=[r for r, _ in selected]), selected


def evaluate(result, pairs, original, aged, audit, index, budget):
    models = {f: mass.spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups, kernels, scales, cache = [], defaultdict(list), {}, {}, {}
    for row, jobs in pairs:
        budget()
        probabilities = {}
        for side, job in jobs.items():
            fold, context, donor, available = job
            assert row['group'] not in fitting[fold]
            if job not in cache:
                n = len(donor)
                if (fold, n) not in kernels:
                    kernels[fold, n] = tuple(mass.factors(models[fold], n, base.AGE_CAP))
                weights = kernels[fold, n]
                skey = fold, n, context
                if skey not in scales:
                    scales[skey] = prior.length.length_scales(weights, context, audit)
                cache[job] = prior.bridge_probability(donor, available, context, weights, scales[skey], audit)
            probabilities[side] = cache[job]
        scores = {k: prior.scores(row['ordered_flags'][k], p)['bridge'] for k, p in probabilities.items()}
        scores['after_minus_before'] = scores['after']-scores['before']
        groups[row['group']].append(scores)
        rows.append(dict(row, probabilities=probabilities, scores=scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in (*SIDES, 'after_minus_before'):
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs))
                for g, rs in sorted(groups.items())]
        contrasts[key] = dict(groups=data, bootstrap=sampler(data, 1301000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_INTERMEDIATE_ORDER_SUPPORT'
    rows = [r['after_minus_before'] for r in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in rows):
        return 'AFTER_ADVANTAGE'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in rows):
        return 'BEFORE_ADVANTAGE'
    if all(r['low'] >= -.01 and r['high'] <= .01 for r in rows):
        return 'WITHIN_ORDER_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, split, folds, budget):
    phase = 'auditor' if audit else 'producer'
    studies = ('E1290', 'E1299', 'E1300')
    saved = {s: base.load(f'data/metadata/{s}_exposure_and_closure.json')[phase]['support'] for s in studies}
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged, geometry = read(view)
        support = {s: saved[s][view] for s in studies}
        result, pairs = prepare(frame, geometry, aged, split, folds, prior.geometry_tools.EXPECTED_LINKS[view],
                                support, audit, budget)
        prepared[view] = result, pairs, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1301_registration.json')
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
            base.near(result, base.readgz(producer_path), 'matched intermediate order')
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
