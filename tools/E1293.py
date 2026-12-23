"""Compare native and known-writing variant gains on shared support."""

from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import product
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1281 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1293'
NATIVE = ('ZL_EVA', 'IT_EVA')
HISTORY = ('facs', 'dipl')
READINGS = (*NATIVE, *HISTORY)
SOURCES = ('E1291', 'E1292')


def score(row, length, count):
    o0, o12 = row['observed']
    e0, e12 = row['expected']
    assert length >= 3 and count > 0
    assert o0 >= 0 and o12 >= 0 and o0+o12 <= count
    assert e0 >= 0 and e12 >= 0 and e0+e12 <= count*(1+1e-12)
    scores = dict(base=0., exact=log2((count+o0)/(count+e0)),
                  variant=log2((count+o12)/(count+e12)),
                  both=log2((count+o0+o12)/(count+e0+e12)))
    base.near(scores, row['scores'], 'archived scores')
    cost = log2((count+e0+e12)/(count+e0))
    cell = (length, bisect_left((4, 12, 24, 48), count), prior.margin_bin(cost/.025)) if count <= 48 else None
    return cell, scores['both']-scores['exact']


def project(native, historical, budget):
    assert native['outcome'] == 'VARIANTS_ADD' and historical['outcome'] == 'UNRESOLVED'
    results = {r: [] for r in READINGS}
    for witness in NATIVE:
        view = native['results'][witness]
        for row, identity in zip(view['scored'], view['eligible'], strict=True):
            budget()
            assert all(row[k] == v for k, v in identity.items())
            assert row['length'] == len(row['target'])
            results[witness].append((row['group'], *score(row, row['length'], row['donor_counts']['page'])))
        assert len(results[witness]) == view['support']['cases']
        assert len({r[0] for r in results[witness]}) == view['support']['groups']
    identities = {r['id']: r for r in historical['selected']}
    assert len(identities) == historical['support']['selected']
    for row in historical['scored']:
        budget()
        identity = identities.pop(row['id'])
        assert all(row[k] == v for k, v in identity.items())
        count = len(row['donor_ids'])
        assert count <= 48 and count == len(set(row['donor_ids']))
        for form, length in zip(HISTORY, row['lengths'], strict=True):
            results[form].append((row['page'], *score(row['readings'][form], length, count)))
    assert not identities and len({r[0] for r in results['facs']}) == historical['support']['pages']
    return results


def aggregate(rows, audit):
    totals = Counter(g for g, _, _ in rows)
    data = defaultdict(dict)
    if audit:
        bins = defaultdict(list)
        for group, cell, gain in rows:
            if cell is not None:
                bins[cell, group].append(gain)
        for (cell, group), gains in bins.items():
            data[cell][group] = len(gains), len(gains)/totals[group], fsum(gains)/totals[group]
    else:
        for group, cell, gain in rows:
            if cell is not None:
                n, old = data[cell].get(group, (0, 0.))
                data[cell][group] = n+1, old+gain
        for groups in data.values():
            for g, (n, score_sum) in groups.items():
                groups[g] = n, n/totals[g], score_sum/totals[g]
    return data, sorted(totals)


def select(data, rows):
    ledger, shared, weights = [], [], []
    for cell in sorted(set().union(*data.values())):
        groups = {r: len(data[r].get(cell, {})) for r in READINGS}
        targets = {r: sum(n for n, _, _ in data[r].get(cell, {}).values()) for r in READINGS}
        admit = min(groups.values()) >= 2
        ledger.append(dict(cell=list(cell), groups=groups, targets=targets, admitted=admit))
        if admit:
            shared.append(cell)
            weights.append(min(fsum(w for _, w, _ in data[r][cell].values()) for r in READINGS))
    support = dict(cells=len(shared), readings={})
    for r in READINGS:
        eligible = [row for c in shared for row in data[r][c].values()]
        support['readings'][r] = dict(total=len(rows[r]),
                                      over_cap=sum(c is None for _, c, _ in rows[r]),
                                      matched=sum(n for n, _, _ in eligible),
                                      groups=len({g for c in shared for g in data[r][c]}),
                                      mass=fsum(w for _, w, _ in eligible))
    required = {r: (100, 12) if r in NATIVE else (150, 20) for r in READINGS}
    support['passes'] = len(shared) >= 8 and all(
        s['matched'] >= required[r][0] and s['groups'] >= required[r][1] for r, s in support['readings'].items())
    return dict(support=support, cells=ledger), shared, np.asarray(weights)/fsum(weights) if weights else np.asarray([])


def evaluate(result, data, groups, shared, weights, audit):
    rng = np.random.default_rng(1293000)
    levels = [sorted(set().union(*(groups[r] for r in readings))) for readings in (NATIVE, HISTORY)]
    predictions = {}
    for labels, readings in zip(levels, (NATIVE, HISTORY), strict=True):
        idx = {g: i for i, g in enumerate(labels)}
        draws = np.vstack((np.ones(len(labels)), rng.exponential(size=(2000, len(labels)))))
        for r in readings:
            active = draws[:, [idx[g] for g in groups[r]]]
            masses, gains = prior.project_draws(data[r], shared, groups[r], active, audit)
            predictions[r] = (gains/masses) @ weights
    summaries, sample = {}, {}
    for native, history in product(NATIVE, HISTORY):
        values = predictions[native]-predictions[history]
        low, high = np.quantile(values[1:], [.025, .975])
        key = native+'_'+history
        summaries[key] = dict(mean=float(values[0]), low=float(low), high=float(high),
                              native=float(predictions[native][0]), historical=float(predictions[history][0]))
        sample[key] = values[1:].tolist()
    result.update(weights=weights.tolist(), draws=sample)
    return summaries


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_VARIANT_OVERLAP'
    rows = summaries.values()
    if all(r['mean'] > .02 and r['low'] > 0 for r in rows):
        return 'NATIVE_RESIDUAL'
    if all(r['mean'] < -.02 and r['high'] < 0 for r in rows):
        return 'HISTORICAL_RESIDUAL'
    if all(r['low'] >= -.02 and r['high'] <= .02 for r in rows):
        return 'SIMILAR_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, native, historical, budget):
    rows = project(native, historical, budget)
    unrestricted = {}
    data, groups = {}, {}
    for r in READINGS:
        data[r], groups[r] = aggregate(rows[r], audit)
        by_group = defaultdict(list)
        for g, _, value in rows[r]:
            by_group[g].append(value)
        unrestricted[r] = fsum(fsum(values)/len(values) for values in by_group.values())/len(by_group)
        previous = native if r in NATIVE else historical
        assert abs(unrestricted[r] - previous['summaries'][r]['both_exact']['mean']) < 1e-12
    result, shared, weights = select(data, rows)
    result['unrestricted_means'] = unrestricted
    summaries = evaluate(result, data, groups, shared, weights, audit) if result['support']['passes'] else {}
    return dict(result, summaries=summaries, outcome=decide(summaries))


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support=result['support'], summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1293_registration.json')
    assert reg['passes_per_file'] == dict(producer=1, auditor=1) and not reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    closures = {study: base.load(f'data/metadata/{study}_exposure_and_closure.json') for study in SOURCES}
    paths = {f'results/{study}/{phase}.json.gz' for study in SOURCES}
    allowed = reg['archives'][phase]
    expected = {p: digest for closure in closures.values() for p, digest in closure[phase]['outputs'].items()}
    assert set(allowed) == paths and allowed == expected
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE' and producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(study):
        path = f'results/{study}/{phase}.json.gz'
        assert path in allowed and path not in consumed
        consumed.append(path)
        payload = json.loads(archive.read_once(path, allowed[path]))
        old = closures[study][phase]
        assert payload['outcome'] == old['outcome']
        base.near(payload['summaries'], old['summaries'], 'archived closure summaries')
        return payload

    try:
        native, history = [read(study) for study in SOURCES]
        result = run(audit, native, history, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'matched earlier-page variant gain')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
