"""Nested held-fold confidence calibration for the E1278 relocation scores."""

from collections import defaultdict
from itertools import combinations
import json
from math import exp, fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1278 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1279'
LOG2 = prior.prior.LOG2
MODELS = ('word', 'local')
METRICS = ('calibrated_difference', 'raw_difference', 'word_calibration',
           'local_calibration', 'difference_change')
BOUNDS = (.25, 4.)


def fold_plan(fitting, queries):
    result = []
    for a, b in combinations(range(5), 2):
        fit = [r for r in fitting if r['fold'] not in (a, b)]
        query = {fold: [(r, src) for r, src in queries if r['fold'] == fold] for fold in (a, b)}
        fit_groups = {r['group'] for r in fit}
        rows = {str(f): len(rs) for f, rs in query.items()}
        groups = {str(f): sorted({r['group'] for r, _ in rs}) for f, rs in query.items()}
        assert not fit_groups & set(groups[str(a)]) and not fit_groups & set(groups[str(b)])
        assert not set(groups[str(a)]) & set(groups[str(b)])
        ready = len(fit) >= 60 and min(rows.values()) >= 15 and min(map(len, groups.values())) >= 3
        ledger = dict(omitted=[a, b], fitting_lines=len(fit), fitting_groups=sorted(fit_groups),
                      query_lines=rows, query_groups=groups, ready=ready)
        result.append((ledger, fit, query))
    return result


def inner_predictions(plans, audit, budget):
    records = {outer: [] for outer in range(5)}
    for ledger, fit, query in plans:
        a, b = ledger['omitted']
        model = prior.prior.masks.refit(fit, audit)
        gap = prior.local.fit_gap(fit, audit)
        for outer, inner in ((a, b), (b, a)):
            for row, src in query[inner]:
                budget()
                pairs = prior.score(row, src, model, gap, audit)
                ident = {key: row[key] for key in ('locus', 'group', 'fold')}
                records[outer].append(dict(ident, margins={m: [p[m+'_log_ratio'] for p in pairs] for m in MODELS}))
    return records


def weighted_margins(rows, model):
    by_group = defaultdict(list)
    for row in rows:
        by_group[row['group']].append(row['margins'][model])
    assert by_group
    out = [(value*LOG2, 1/(len(by_group)*len(lines)*len(pairs)))
           for lines in by_group.values() for pairs in lines for value in pairs]
    assert abs(fsum(w for _, w in out)-1) < 1e-10
    return out


def calibrate(values, audit):
    assert any(x != 0 for x, _ in values)
    lo, hi = BOUNDS
    if audit:
        def derivative(s):
            def tail(t):
                a = exp(-abs(t))
                return a/(1+a) if t >= 0 else 1/(1+a)
            return fsum(-w*x*tail(s*x) for x, w in values)
    else:
        x, w = np.asarray(values).T
        def derivative(s):
            return float(np.sum(-w*x*np.exp(-np.logaddexp(0., s*x))))
    d0, d1 = derivative(lo), derivative(hi)
    if d0 >= 0:
        scale, status = lo, 'LOWER_CAP'
    elif d1 <= 0:
        scale, status = hi, 'UPPER_CAP'
    else:
        for _ in range(60):
            mid = (lo+hi)/2
            if derivative(mid) > 0:
                hi = mid
            else:
                lo = mid
        scale, status = (lo+hi)/2, 'INTERIOR'
    def loss(s):
        return fsum(w*float(np.logaddexp(0., -s*x))/LOG2 for x, w in values)
    raw, calibrated = loss(1.), loss(scale)
    assert calibrated <= raw+1e-10
    return dict(scale=scale, status=status, loss_raw=raw, loss_calibrated=calibrated,
                derivative=derivative(scale))


def verify_outer(queries, old):
    by_locus = {r['locus']: r for r in old['scored']}
    assert len(by_locus) == len(queries) == len(old['scored'])
    for row, _ in queries:
        saved = by_locus[row['locus']]
        assert all(saved[k] == row[k] for k in ('group', 'fold', 'page'))
        assert [p['pair_index'] for p in saved['pairs']] == [
            p['pair_index'] for p in row['candidates'] if p['relocated'] is not None]
        assert row['group'] not in old['fits'][row['fold']]['groups']
        for pair in saved['pairs']:
            for m in MODELS:
                expected = list(prior.binary_score(pair[m+'_log_ratio']*LOG2))
                base.near(expected, pair[m+'_log2'], 'archived odds')
    return by_locus


def evaluate(result, queries, old, inner, audit, budget):
    by_locus = verify_outer(queries, old)
    fits = {}
    for outer, rows in inner.items():
        assert rows and all(row['fold'] != outer for row in rows)
        assert len({r['locus'] for r in rows}) == len(rows)
        assert len(rows) == sum(r['fold'] != outer for r, _ in queries)
        fits[str(outer)] = {m: calibrate(weighted_margins(rows, m), audit) for m in MODELS}
    grouped, scored = defaultdict(list), []
    for row, _ in queries:
        budget()
        fit = fits[str(row['fold'])]
        pairs = []
        for p in by_locus[row['locus']]['pairs']:
            raw = {m: p[m+'_log2'][0] for m in MODELS}
            new = {}
            for m in MODELS:
                original_ratio = p[m+'_log_ratio']*LOG2
                scaled = fit[m]['scale']*original_ratio
                assert np.sign(scaled) == np.sign(original_ratio)
                new[m] = prior.binary_score(scaled)[0]
            values = dict(calibrated_difference=new['word']-new['local'], raw_difference=raw['word']-raw['local'],
                          word_calibration=new['word']-raw['word'], local_calibration=new['local']-raw['local'])
            values['difference_change'] = values['word_calibration']-values['local_calibration']
            pairs.append(dict(pair_index=p['pair_index'], raw=raw, calibrated=new, metrics=values))
        ident = {k: row[k] for k in ('locus', 'page', 'group', 'fold')}
        scored.append(dict(ident, pairs=pairs))
        grouped[row['group']].append({k: fsum(p['metrics'][k] for p in pairs)/len(pairs) for k in METRICS})
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in METRICS:
        data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs)) for g, rs in sorted(grouped.items())]
        contrasts[key] = sampler(data, 1279000)
    summaries = {key: value['summary'] for key, value in contrasts.items()}
    assert abs(summaries['raw_difference']['mean']-old['contrasts']['word_local']['summary']['mean']) < 1e-9
    assert abs(summaries['calibrated_difference']['mean']-summaries['raw_difference']['mean']
               -summaries['difference_change']['mean']) < 1e-9
    result.update(scored=scored, inner_predictions={str(k): v for k, v in inner.items()},
                  fits=fits, contrasts=contrasts)
    return summaries


def decide(summary):
    row = summary['calibrated_difference']
    if row['mean'] > .02 and row['low'] > 0:
        return 'WORD_CALIBRATED_GAIN'
    if row['mean'] < -.02 and row['high'] < 0:
        return 'LOCAL_CALIBRATED_GAIN'
    if row['low'] >= -.02 and row['high'] <= .02:
        return 'SIMILAR_AT_MARGIN'
    return 'UNRESOLVED'


def run(audit, read, old, budget, expected=prior.EXPECTED):
    result, queries, fitting = prior.prepare([read(view) for view in base.VIEWS], audit, expected)
    saved = old['results']['paired']
    for key in ('dispositions', 'exclusions', 'support', 'agreed_lines'):
        assert result[key] == saved[key], key
    plans = fold_plan(fitting, queries)
    result['fold_plan'] = [p[0] for p in plans]
    fit_ready = result['support']['passes'] and all(p[0]['ready'] for p in plans)
    inner = inner_predictions(plans, audit, budget) if fit_ready else {}
    nonzero = {str(f): {m: sum(abs(x) > 1e-10 for r in rows for x in r['margins'][m]) for m in MODELS}
               for f, rows in inner.items()}
    ready = fit_ready and all(min(x.values()) > 0 for x in nonzero.values())
    result['support'].update(nested_ready=fit_ready, nonzero_margins=nonzero, calibration_ready=ready)
    summaries = evaluate(result, queries, saved, inner, audit, budget) if ready else {}
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_CALIBRATION_SUPPORT'
    return dict(outcome=outcome, results={'paired': result}, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1279_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    closure = base.load('data/metadata/E1278_exposure_and_closure.json')
    archive_path = f'results/E1278/{phase}.json.gz'
    assert reg['archives'][phase] == closure[phase]['outputs']
    assert set(reg['archives'][phase]) == {archive_path}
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

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        consumed.append(archive_path)
        saved = json.loads(archive.read_once(archive_path, allowed[archive_path]))
        assert saved['outcome'] == closure[phase]['outcome']
        base.near(saved['summaries'], closure[phase]['summaries'])
        result = run(audit, read, saved, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'nested confidence calibration')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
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
