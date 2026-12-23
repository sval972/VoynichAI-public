"""Exact expected adjacent word recurrence under the frozen position laws."""

from collections import defaultdict
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1192 as address, E1194 as archive, E1204 as spaces

OUT = 'results/E1206'
MODELS = ('POOLED_FULL', 'AGE_SEP')


def word_factors(model, with_age):
    _, full, ages, hazard = model
    first = full[:-1, -1, :]
    second = full[-1, :-1, :]
    first_stop = first * hazard[:-1, -1, :]
    second_stop = second * hazard[-1, :-1, :]
    inner_stop = []
    inner_cont = []
    for age in range(3, base.AGE_CAP + 1):
        p = ages[age] if with_age and age in ages else full[:-1, :-1]
        h = hazard[:-1, :-1] if age < base.AGE_CAP else 1.
        inner_stop.append(p * h)
        inner_cont.append(p * (1 - h))
    return first - first_stop, first_stop, second - second_stop, second_stop, np.array(inner_cont), np.array(inner_stop)


def suffix_backward(second_cont, second_stop, cont, stop, power):
    future = np.zeros_like(stop[0])
    for c, s in zip(cont[::-1], stop[::-1]):
        future = s**power + np.einsum('lrg,rge->lre', c**power, future)
    return second_stop**power + np.einsum('fg,fge->fe', second_cont**power, future)


def suffix_forward(second_cont, second_stop, cont, stop, power):
    size = len(second_cont)
    index = np.arange(size)
    state = np.zeros_like(stop[0])
    state[index, index, :] = second_cont**power
    total = second_stop**power
    for c, s in zip(cont, stop):
        total += np.einsum('flr,lre->fe', state, s**power)
        state = np.einsum('flr,lrg->frg', state, c**power)
    assert not state.any()
    return total


def kernels(first_cont, first_stop, second_cont, second_stop, inner_cont, inner_stop, audit):
    suffix = suffix_forward if audit else suffix_backward
    end = suffix(second_cont, second_stop, inner_cont, inner_stop, 1)
    same = suffix(second_cont, second_stop, inner_cont, inner_stop, 2)
    transition = first_stop + first_cont @ end
    repeats = first_stop @ np.diag(first_stop) + np.einsum('bf,cf,fc->b', first_cont, first_cont, same)
    assert np.max(np.abs(transition.sum(axis=1) - 1)) < 1e-12
    assert np.all((transition >= 0) & (repeats[:, None] >= 0)) and np.max(repeats) <= 1
    return transition, repeats


def expected(transition, repeats, mu, audit):
    p = 2 / (2 + float(mu))
    q = 1 - p
    if audit:
        power = repeats.copy()
        result = np.zeros_like(repeats)
        for j in range(10000):
            if float(repeats.max()) * q**j * ((1 + j*p) / p + q/p) < 1e-14:
                return result
            result += q**j * (1 + j*p) * power
            power = transition @ power
        raise ArithmeticError('Unbounded count-tail summation')
    matrix = np.eye(len(repeats)) - q * transition
    basic = np.linalg.solve(matrix, repeats)
    result = basic + p * np.linalg.solve(matrix, q * transition @ basic)
    assert np.all((result >= 0) & (result <= 1 + float(mu)))
    return result


def fixed_count(transition, repeats, k):
    total = np.zeros_like(repeats)
    power = repeats.copy()
    for _ in range(k - 1):
        total += power
        power = transition @ power
    return total


def observed_repeats(events, audit):
    if audit:
        ends = [-1, *(i for i, (_, _, stop) in enumerate(events) if stop)]
        words = [tuple(events[i][0][2] for i in range(a + 1, b + 1)) for a, b in zip(ends, ends[1:])]
        assert ends[-1] == len(events) - 1
    else:
        words, current = [], []
        for cell, _, stop in events:
            current.append(cell[2])
            if stop:
                words.append(tuple(current))
                current = []
        assert not current
    return sum(a == b for a, b in zip(words, words[1:])), len(words)


def evaluate(lines, original, aged, counts, index, audit, budget):
    archived = {row['source_index']: row for row in counts['records']}
    assert len(archived) == len(lines)
    models = {}
    rows, grouped = [], defaultdict(list)
    for fold, count in enumerate(counts['count_fits']):
        assert count['fold'] == fold
        mu = Fraction(count['mu'])
        params = spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        selected = [line for line in lines if line['fold'] == fold]
        assert {r['group'] for r in selected}.isdisjoint(original['folds'][str(fold)]['groups'])
        fits = {}
        for name in MODELS:
            transition, repeats = kernels(*word_factors(params, name == 'AGE_SEP'), audit)
            mean = expected(transition, repeats, mu, audit)
            fits[name] = transition, repeats, mean
        models[str(fold)] = dict(mu=str(mu), models={name: dict(T=t.tolist(), R=r.tolist(), expected=e.tolist())
                                                    for name, (t, r, e) in fits.items()})
        fixed = {}
        for line in selected:
            archive_row = archived[line['source_index']]
            assert all(archive_row[k] == line[k] for k in ('group', 'locus'))
            encoded = json.dumps(line['events'], separators=(',', ':')).encode('ascii')
            digest = hashlib.sha256(encoded).hexdigest()
            assert digest == archive_row['event_sha256']
            observed, k = observed_repeats(line['events'], audit)
            assert k == line['supplied_tail_words'] == archive_row['original_count_audit_only']
            if k not in fixed:
                fixed[k] = {name: fixed_count(t, r, k) for name, (t, r, _) in fits.items()}
            initial = address.INDEX[line['events'][0][0][0]]
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'], event_sha256=digest,
                       observed=observed, opportunities=k - 1, expected_opportunities=1 + float(mu),
                       expected={name: float(fits[name][2][initial]) for name in MODELS},
                       count_given={name: float(fixed[k][name][initial]) for name in MODELS})
            rows.append(row)
            grouped[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for mode in ('expected', 'count_given'):
        contrasts[mode] = {}
        for name in MODELS:
            groups = [dict(group=g, glyphs=len(rs), gain_bits=math.fsum(r['observed'] - r[mode][name] for r in rs))
                      for g, rs in sorted(grouped.items())]
            contrasts[mode][name] = sampler(groups, 1206000 + index)
    contrasts['model_difference'] = {}
    for mode in ('expected', 'count_given'):
        effects = [dict(group=g, glyphs=len(rs), gain_bits=math.fsum(r[mode]['AGE_SEP'] - r[mode]['POOLED_FULL'] for r in rs))
                   for g, rs in sorted(grouped.items())]
        contrasts['model_difference'][mode] = sampler(effects, 1206000 + index)
    total = dict(observed=sum(r['observed'] for r in rows), observed_opportunities=sum(r['opportunities'] for r in rows),
                 expected_opportunities=math.fsum(r['expected_opportunities'] for r in rows),
                 expected={name: math.fsum(r['expected'][name] for r in rows) for name in MODELS},
                 count_given={name: math.fsum(r['count_given'][name] for r in rows) for name in MODELS})
    return dict(rows=rows, fits=models, contrasts=contrasts, total=total)


def decision(summaries):
    records = [v['expected']['AGE_SEP'] for v in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in records):
        return 'AGE_UNDERPREDICTS'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in records):
        return 'AGE_OVERPREDICTS'
    if all(r['low'] >= -.01 and r['high'] <= .01 for r in records):
        return 'AGE_WITHIN_MARGIN'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1206_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        for path, digest in old['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, totals = [], {}, {}, {}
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
        for i, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            lines, excluded = base.project(frame, audit)
            original, aged, counts = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198', 'E1205')]
            assert excluded == original['excluded'] == counts['excluded']
            result = evaluate(lines, original, aged, counts, i, audit, budget)
            result['excluded'] = excluded
            summaries[view] = {mode: {name: z['summary'] for name, z in part.items()} for mode, part in result['contrasts'].items()}
            totals[view] = result['total']
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), 'results')
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        assert set(consumed) == set(allowed)
        outcome = decision(summaries)
        if audit:
            base.near(summaries, old['summaries'], 'summaries')
            assert outcome == old['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, totals=totals,
                       seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
