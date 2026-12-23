"""Fit conditional position weights on an unchanged two-sided reference."""

from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1221 as both
from tools.E1221 import archive, base, cut, edge

OUT = 'results/E1222'
RIDGE = 4.0
TOL = 1e-8
MEASURES = (*both.MEASURES, 'calibrated_minus_original')


def objective(offset, mass, target, weights, hessian):
    logits = mass + offset
    pivot = logits.max(axis=1)
    exponent = np.exp(logits - pivot[:, None])
    partition = exponent.sum(axis=1)
    p = exponent / partition[:, None]
    value = float(weights @ (pivot + np.log(partition)) - target @ offset + RIDGE/2 * (offset @ offset))
    expected = weights @ p
    gradient = expected - target + RIDGE * offset
    curvature = np.diag(expected + RIDGE) - p.T @ (p * weights[:, None]) if hessian else None
    return value, gradient, curvature


def fit_offset(mass, observed, audit):
    assert len(mass) == len(observed) > 0
    target = np.bincount(observed, minlength=mass.shape[1])
    if audit:
        mass, weights = np.unique(mass, return_counts=True, axis=0)
    else:
        weights = np.ones(len(mass))
    offset = np.zeros(mass.shape[1])
    origin = objective(offset, mass, target, weights, False)[0]
    for _ in range(80):
        value, gradient, hessian = objective(offset, mass, target, weights, True)
        if np.max(np.abs(gradient)) < TOL:
            assert value <= origin + 1e-10
            return offset
        update = np.linalg.solve(hessian, gradient)
        for step in range(24):
            candidate = offset - 2.0**(-step) * update
            trial, _, _ = objective(candidate, mass, target, weights, False)
            if trial <= value + 1e-12 * max(1, abs(value)):
                offset = candidate
                break
        else:
            raise ArithmeticError('No descending conditional weight update')
    raise ArithmeticError('Conditional weight convergence cap reached')


def log_masses(model, events):
    prior, pairs, _, _, _ = model
    return np.log(pairs[0, events[:, 0]]) + np.log(pairs[1, events[:, 1]]) + np.log(prior)


def fit_clocks(mass, events, audit):
    pooled = fit_offset(mass, events[:, 2], audit)
    calibrated = mass + pooled
    position = np.array([[fit_offset(calibrated[events[:, axis] == pos], events[events[:, axis] == pos, 2], audit)
                          for pos in range(5)] for axis in (3, 4)])
    return pooled, position


def score(mass, glyph, start, end, offsets, audit):
    pooled, positions = offsets
    logits = np.stack((mass, mass + pooled, mass + pooled + positions[0, start], mass + pooled + positions[1, end]))
    if audit:
        scores = []
        for row in logits:
            pivot = max(row)
            total = pivot + math.log(math.fsum(math.exp(value - pivot) for value in row))
            scores.append((row[glyph] - total) / math.log(2))
    else:
        pivot = logits.max(axis=1)
        total = pivot + np.log(np.exp(logits - pivot[:, None]).sum(axis=1))
        scores = (logits[:, glyph] - total) / math.log(2)
    original, baseline, start_score, end_score = scores
    return start_score-baseline, end_score-baseline, end_score-start_score, baseline-original


def evaluate(lines, prior, index, audit, budget):
    archived = {row['source_index']: row for row in prior['rows']}
    assert len(archived) == len(lines)
    rows, fits, by_group = [], {}, defaultdict(list)
    for fold in range(5):
        training = [line for line in lines if line['fold'] != fold]
        query = [line for line in lines if line['fold'] == fold]
        groups = sorted({line['group'] for line in training})
        old_fit = prior['fits'][str(fold)]
        assert groups == old_fit['groups'] and not set(groups) & {line['group'] for line in query}
        events = [event for line in training for event in line['flanks']]
        model = both.fit(events, audit)
        assert np.array_equal(model[3], old_fit['sides']) and np.array_equal(model[4], old_fit['clocks'])
        events = np.asarray(events)
        offsets = fit_clocks(log_masses(model, events), events, audit)
        fits[str(fold)] = dict(groups=groups, pooled=offsets[0].tolist(), clocks=offsets[1].tolist())
        for line in query:
            old = archived[line['source_index']]
            events = [event for event in line['flanks'] if event[-2] != event[-1]]
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'],
                       glyphs=len(line['events']), shifted=len(events))
            assert all(old[key] == value for key, value in row.items())
            terms = [score(mass, glyph, start, end, offsets, audit) for mass, (_, _, glyph, start, end) in
                     zip(log_masses(model, np.asarray(events)), events, strict=True)] if events else []
            row['gains'] = {key: math.fsum(term[i] for term in terms) for i, key in enumerate(MEASURES)}
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in MEASURES:
        groups = [dict(group=g, glyphs=sum(row['glyphs'] for row in rs), shifted=sum(row['shifted'] for row in rs),
                       gain_bits=math.fsum(row['gains'][key] for row in rs)) for g, rs in sorted(by_group.items())]
        primary = [dict(group=row['group'], glyphs=row['shifted'], gain_bits=row['gain_bits'])
                   for row in groups if row['shifted']]
        contrasts[key] = dict(groups=groups, shifted=sampler(primary, 1222000 + index),
                              all_tail=sampler(groups, 1222000 + index))
    return dict(rows=rows, fits=fits, contrasts=contrasts)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1222_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, totals, all_tail = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            saved = read(f'results/E1213/{phase}/{view}_readiness.json.gz')
            prior = read(f'results/E1221/{phase}/{view}.json.gz')
            lines, ready = edge.prepare(frame, view, audit)
            assert saved == dict(original=original, **ready) and ready['ready']
            assert prior['excluded'] == ready['excluded']
            for line, record in zip(lines, ready['records'], strict=True):
                words, _ = cut(line['events'], audit)
                line['flanks'] = list(both.positions(words, audit))
                assert line['source_index'] == record['source_index']
                assert sum(a != b for _, _, _, a, b in line['flanks']) == record['shifted']
            result = evaluate(lines, prior, index, audit, budget)
            result['excluded'] = ready['excluded']
            totals[view] = dict(lines=len(lines), glyphs=sum(row['glyphs'] for row in result['rows']),
                                groups=len(ready['shifted_by_group']), shifted=sum(row['shifted'] for row in result['rows']))
            assert totals[view]['shifted'] == ready['shifted']
            summaries[view] = {key: value['shifted']['summary'] for key, value in result['contrasts'].items()}
            all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = both.decide(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       all_tail=all_tail, totals=totals, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'all_tail')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
