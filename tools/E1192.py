"""Test a two-input additive log-odds law against joint shelf addresses."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base

OUT = 'results/E1192'
STATES = (*base.UNITS, base.SPACE)
INDEX = {glyph: i for i, glyph in enumerate(STATES)}
SHAPE = (len(STATES), len(STATES), len(base.UNITS))
MODELS = ('RIGHT', 'SEPARABLE', 'FULL')
CONTRASTS = {'separable_minus_right': (1, 0), 'separable_minus_full': (1, 2)}
TOL = 1e-12


def relative_margin_error(table, margins):
    return max(float(np.max(np.abs(table.sum(axis=i, keepdims=True) - m) / np.where(m, m, 1)))
               for i, m in enumerate(margins))


def separable(counts, audit=False):
    support = counts > 0
    margins = [counts.sum(axis=i, keepdims=True) for i in range(3)]
    if audit:
        table = np.where(support, margins[0] * margins[1], 0.)
        axes = (2, 0, 1)
    else:
        table = support.astype(float)
        axes = (0, 1, 2)
    for _ in range(5000):
        for axis in axes:
            current = table.sum(axis=axis, keepdims=True)
            ratio = np.divide(margins[axis], current, out=np.ones_like(current), where=current != 0)
            table *= ratio
        if relative_margin_error(table, margins) <= TOL:
            return table
    raise ArithmeticError('No three-margin convergence in 5000 cycles')


def normalize(counts):
    mass = counts.sum(axis=2, keepdims=True)
    return np.divide(counts, mass, out=np.zeros_like(counts), where=mass != 0)


def probability_tables(frequencies, audit):
    fitted = separable(frequencies, audit)
    available = frequencies.sum(axis=2) > 0
    assert np.array_equal(fitted > 0, frequencies > 0)
    assert relative_margin_error(fitted, [frequencies.sum(axis=i, keepdims=True) for i in range(3)]) <= TOL
    separated = normalize(fitted)
    assert np.all(np.abs(separated.sum(axis=2)[available] - 1) < 1e-14)
    odds = np.log(np.where(available[:, :, None], separated, 1.))
    odds -= odds[:, :, :1].copy()
    interaction = odds - odds[:1, :, :] - odds[:, :1, :] + odds[0, 0, :]
    assert np.max(np.abs(interaction[available])) < 1e-10
    right = np.broadcast_to(normalize(frequencies.sum(axis=0, keepdims=True)), frequencies.shape)
    return np.stack((right, separated, normalize(frequencies)))


def fit(lines, audit):
    if audit:
        counts = Counter((cell, stop) for line in lines for cell, _, stop in line['events'])
        visits = np.zeros(SHAPE, dtype=np.int64)
        stops = np.zeros_like(visits)
        for (cell, stop), count in counts.items():
            index = tuple(INDEX[glyph] for glyph in cell)
            visits[index] += count
            if stop:
                stops[index] += count
    else:
        visits = np.zeros(SHAPE, dtype=np.int64)
        stops = np.zeros_like(visits)
        for line in lines:
            for (left, right, glyph), _, stop in line['events']:
                index = (INDEX[left], INDEX[right], INDEX[glyph])
                visits[index] += 1
                stops[index] += stop
    assert not np.any(visits[-1, -1, :])
    frequencies = visits + .5
    frequencies[-1, -1, :] = 0
    tables = probability_tables(frequencies, audit)
    return tables, (stops + .5) / (visits + 1), visits, stops


def score(line, probabilities, hazards):
    logs = [[] for _ in MODELS]
    stops = []
    for cell, age, stop in line['events']:
        assert 1 <= age < base.AGE_CAP
        index = tuple(INDEX[glyph] for glyph in cell)
        for terms, p in zip(logs, probabilities[(slice(None), *index)]):
            terms.append(math.log(p))
        h = hazards[index]
        stops.append(math.log(h) if stop else math.log1p(-h))
    identity = {k: v for k, v in line.items() if k != 'events'}
    event_bytes = json.dumps(line['events'], separators=(',', ':')).encode('ascii')
    return dict(identity, events=len(stops), event_sha256=hashlib.sha256(event_bytes).hexdigest(),
                common_stop=math.fsum(stops), glyph_logps=list(map(math.fsum, logs)))


def evaluate(frame, view, view_index, audit, budget):
    lines, excluded = base.project(frame, audit)
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    assert (len(lines), len({line['group'] for line in lines}), sum(len(row['events']) for row in lines)) == expected
    by_group = defaultdict(list)
    rows = []
    folds = {}
    for fold in range(5):
        fitting = [row for row in lines if row['fold'] != fold]
        query = [row for row in lines if row['fold'] == fold]
        fit_groups = sorted({row['group'] for row in fitting})
        assert not set(fit_groups) & {row['group'] for row in query}
        tables, hazards, visits, stops = fit(fitting, audit)
        folds[str(fold)] = dict(groups=fit_groups, visits=visits.tolist(), stops=stops.tolist(), tables=tables.tolist())
        for line in query:
            result = score(line, tables, hazards)
            rows.append(result)
            by_group[result['group']].append(result)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key, (higher, lower) in CONTRASTS.items():
        groups = []
        for group, records in sorted(by_group.items()):
            n = sum(row['events'] for row in records)
            bits = math.fsum(row['glyph_logps'][higher] - row['glyph_logps'][lower] for row in records) / math.log(2)
            groups.append(dict(group=group, glyphs=n, gain_bits=bits))
        contrasts[key] = dict(groups=groups, bootstrap=sampler(groups, 1192000 + view_index))
    return dict(excluded=excluded, folds=folds, line_scores=rows, contrasts=contrasts)


def decision(summaries):
    sufficient = all(r['separable_minus_right']['mean'] > .005 and r['separable_minus_right']['low'] > 0
                     and r['separable_minus_full']['low'] > -.005 for r in summaries.values())
    joint = all(r['separable_minus_full']['mean'] < -.005 and r['separable_minus_full']['high'] < 0
                for r in summaries.values())
    if sufficient:
        return 'SEPARABLE_SUFFICIENT'
    if joint:
        return 'JOINT_ADVANTAGE'
    return 'UNRESOLVED'


def compare_results(current, saved):
    for key in ('excluded', 'original'):
        assert current[key] == saved[key]
    for fold, model in current['folds'].items():
        old = saved['folds'][fold]
        for key in ('groups', 'visits', 'stops'):
            assert model[key] == old[key]
        assert np.max(np.abs(np.array(model['tables']) - np.array(old['tables']))) < 1e-10
    base.near(current['line_scores'], saved['line_scores'], 'line_scores')
    for key, entry in current['contrasts'].items():
        old = saved['contrasts'][key]
        assert len(entry['groups']) == len(old['groups'])
        for a, b in zip(entry['groups'], old['groups']):
            assert a['group'] == b['group'] and a['glyphs'] == b['glyphs']
            assert abs(a['gain_bits'] - b['gain_bits']) < 2e-8
        base.near(entry['bootstrap'], old['bootstrap'], 'bootstrap')


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1192_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries = [], {}, {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            source = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(source)
            blob = (ROOT / source).read_bytes()
            assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == base.SOURCES[source]
            raw = gzip.decompress(blob)
            assert len(raw) <= 64 * 1024**2
            decoded_bytes += len(raw)
            frame = json.loads(raw)
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            result = evaluate(frame, view, index, audit, budget)
            result['original'] = original
            summaries[view] = {key: entry['bootstrap']['summary'] for key, entry in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                compare_results(result, base.readgz(f'{OUT}/producer/{view}.json.gz'))
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries)
        if audit:
            base.near(summaries, production['summaries'], 'summaries')
            assert outcome == production['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       seconds=time.monotonic() - start, sources_consumed=consumed, decoded_bytes=decoded_bytes,
                       output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
