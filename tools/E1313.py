"""Score a single replacement with group and stripped-spelling exclusion."""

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
from tools import E1306 as train

base, archive, prior = train.base, train.archive, train.prior
mass = prior.mass
OUT = 'results/E1313'
REG = 'data/metadata/E1313_registration.json'
ORIGINAL = 'data/metadata/E1306_exposure_and_closure.json'
NAMES = {'bridge': 'direction', 'unbridged': 'symmetric', 'base': 'base'}
CONTRASTS = tuple(combinations(NAMES.values(), 2))


def training_for(records, fold):
    return (row for row in records if row['fold'] != fold)


def prepare(rows, excluded, old, budget):
    targets, layout = train.visible_targets(rows, budget)
    assert len(rows) == old['lines'] and len(targets) == old['visible_targets'] and layout == old['layout']
    records = []
    glyph = mass.address.INDEX.__getitem__
    for entry, target, context, _, donors in targets:
        budget()
        target = tuple(map(glyph, target))
        for spelling in sorted(set(donors)):
            donor = tuple(map(glyph, spelling))
            changed = prior.changes(donor, target)
            if len(changed) == 1:
                j, = changed
                records.append(dict(entry, donor=donor, position=j, context=glyph(context),
                                    source_sign=donor[j], target_sign=target[j],
                                    skeleton=donor[:j]+donor[j+1:]))
    folds = sorted({r['fold'] for r in records})
    adequate = []
    for fold in folds:
        fitting = list(training_for(records, fold))
        overall = Counter(r['source_sign'] for r in fitting)
        same = Counter((r['skeleton'], r['source_sign']) for r in fitting)
        for row in records:
            budget()
            if row['fold'] != fold:
                continue
            row['calibration_count'] = overall[row['source_sign']]-same[row['skeleton'], row['source_sign']]
            if row['calibration_count'] >= 20:
                adequate.append(row)
    jobs = {(r['context'], r['donor'], r['position']) for r in records}
    work = len(folds)*(len(base.UNITS)-1)*sum(len(donor) for _, donor, _ in jobs)
    groups = len({r['group'] for r in records})
    supported_groups = len({r['group'] for r in adequate})
    support = dict(lines=len(rows), layout=layout, visible_targets=len(targets), pairs=len(records),
                   groups=groups, supported_pairs=len(adequate), supported_groups=supported_groups,
                   distinct_jobs=len(folds)*len(jobs), glyph_factors=work,
                   passes=len(records) >= 100 and groups >= 12
                   and len(adequate) >= 60 and supported_groups >= 10 and work <= 50000000)
    eligible = [dict(row, donor=list(row['donor']), skeleton=list(row['skeleton'])) for row in records]
    return dict(support=support, excluded=excluded, eligible=eligible), records


def baseline(donor, position, context, weights, audit):
    v = weights[0].shape[2]
    candidates = np.tile(donor, (v, 1))
    candidates[:, position] = np.arange(v)
    history = np.column_stack((np.full(v, context), np.full(v, v), candidates))
    factors = np.ones(v)
    affected = (range(len(donor)-1, -1, -1) if audit
                else range(position, min(position+3, len(donor))))
    for i in affected:
        terms = weights[i][tuple(history[:, i:i+3].T)]
        factors *= terms/terms.max()
    factors[donor[position]] = 0
    normalized = factors/fsum(factors)
    assert all(p > 0 for i, p in enumerate(normalized) if i != donor[position])
    return normalized


def add_evidence(matrix, row, prediction):
    source, target = row['source_sign'], row['target_sign']
    matrix[0, source, target] += 1
    matrix[1, source, :] += prediction


def calibration(fitting, exclusions, predict, v, budget):
    total = np.zeros((2, v, v))
    withheld = defaultdict(lambda: np.zeros((2, v, v)))
    for row in fitting:
        budget()
        p = predict(row)
        add_evidence(total, row, p)
        if row['skeleton'] in exclusions:
            add_evidence(withheld[row['skeleton']], row, p)
    return total, withheld


def gains(probabilities, source, target, evidence):
    observed, expected = evidence
    assert np.min(evidence) >= -1e-8
    expected = np.maximum(expected, 0)
    direction = (observed[source]+2)/(expected[source]+2)
    symmetric = (observed[source]+observed[:, source]+2)/(expected[source]+expected[:, source]+2)

    def gain(weights):
        return log2(weights[target]/fsum(probabilities*weights))

    return dict(direction=gain(direction), symmetric=gain(symmetric), base=0.)


def evaluate(result, records, original, aged, audit, index, budget):
    v = len(base.UNITS)
    rows, grouped = [], defaultdict(list)
    for fold in sorted({r['fold'] for r in records}):
        model = mass.spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        baseline_groups = set(original['folds'][str(fold)]['groups']) | set(aged['fits'][str(fold)]['groups'])
        held = [r for r in records if r['fold'] == fold]
        assert not baseline_groups & {r['group'] for r in held}
        kernels, cache = {}, {}

        def predict(row):
            key = row['donor'], row['position'], row['context']
            if key not in cache:
                n = len(key[0])
                if n not in kernels:
                    kernels[n] = tuple(mass.factors(model, n, base.AGE_CAP))
                cache[key] = baseline(*key, kernels[n], audit)
            return cache[key]

        total, withheld = calibration(training_for(records, fold), {r['skeleton'] for r in held}, predict, v, budget)
        for row in held:
            budget()
            p = predict(row)
            source, target = row['source_sign'], row['target_sign']
            evidence = total-withheld[row['skeleton']] if row['skeleton'] in withheld else total
            assert int(evidence[0, source].sum()) == row['calibration_count']
            scores = gains(p, source, target, evidence)
            grouped[row['group']].append(scores)
            rows.append(dict(row, donor=list(row['donor']), skeleton=list(row['skeleton']),
                             base_target=float(p[target]), scores=scores))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in CONTRASTS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                for g, rs in sorted(grouped.items())]
        contrasts[a+'_'+b] = dict(groups=data, bootstrap=sampler(data, 1313000+index))
    result.update(scored=rows, contrasts=contrasts)
    return {k: r['bootstrap']['summary'] for k, r in contrasts.items()}


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_REPLACEMENT_TRANSFER'
    mapped = {v: {a+'_'+b: s[NAMES[a]+'_'+NAMES[b]] for a, b in prior.CONTRASTS}
              for v, s in summaries.items()}
    outcome = prior.decide(mapped)
    winner = outcome.split('_')[0].lower()
    if winner in NAMES:
        return NAMES[winner].upper()+'_REPLACEMENT_ADVANTAGE'
    if all(s[k]['mean'] > .01 and s[k]['low'] > 0 for s in summaries.values()
           for k in ('direction_base', 'symmetric_base')):
        return 'TRANSFER_DIRECTION_UNRESOLVED'
    return outcome


def run(audit, read, budget, old_support):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        rows, excluded = train.train_tails(frame, audit)
        result, records = prepare(rows, excluded, old_support[view], budget)
        prepared[view] = result, records, original, aged
    results = {v: row[0] for v, row in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, row) in enumerate(prepared.items()):
            summaries[view] = evaluate(*row, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load(REG)
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193', 'E1198') for view in base.VIEWS}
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
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198')]
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget, base.load(ORIGINAL)[phase]['support'])
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, base.readgz(producer_path), 'cross-skeleton replacement')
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
