"""Test edge-distance information with two glyphs supplied on each side."""

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1213 as edge
from tools.E1207 import cut
from tools.E1213 import archive, base

OUT = 'results/E1221'
N = len(base.UNITS)
INDEX = {glyph: i for i, glyph in enumerate(base.UNITS)}
MEASURES = ('start_minus_pooled', 'end_minus_pooled', 'end_minus_start')


def positions(words, audit):
    for word in words:
        if audit:
            windows = (tuple(word[i - 2:i + 3]) for i in range(2, len(word) - 2))
        else:
            windows = zip(word, word[1:], word[2:], word[3:], word[4:])
        for start, (far_left, near_left, target, near_right, far_right) in enumerate(windows, 3):
            end = len(word) + 1 - start
            if edge.matched.eligible(start, end):
                yield (INDEX[far_left] * N + INDEX[near_left], INDEX[far_right] * N + INDEX[near_right],
                       INDEX[target], start - 3, end - 3)


def fit(events, audit, n=N):
    sides = np.zeros((2, n*n, n), dtype=int)
    clocks = np.zeros((2, 5, n), dtype=int)
    if audit:
        for (left, right, glyph, start, end), multiplicity in Counter(events).items():
            sides[0, left, glyph] += multiplicity
            sides[1, right, glyph] += multiplicity
            clocks[0, start, glyph] += multiplicity
            clocks[1, end, glyph] += multiplicity
    else:
        left, right, glyph, start, end = np.asarray(events).T
        np.add.at(sides[0], (left, glyph), 1)
        np.add.at(sides[1], (right, glyph), 1)
        np.add.at(clocks[0], (start, glyph), 1)
        np.add.at(clocks[1], (end, glyph), 1)
    target = sides[0].sum(axis=0)
    assert np.array_equal(sides.sum(axis=1), clocks.sum(axis=1))
    assert np.array_equal(sides[1].sum(axis=0), target) and target.sum() == len(events)
    prior = (target + .5) / (target.sum() + .5*n)
    marginal = (sides.sum(axis=2) + .5) / (target.sum() + .5*n*n)
    pair = (sides + 4*marginal[:, :, None]) / (target + 4)
    position = (clocks + 4*prior) / (clocks.sum(axis=2, keepdims=True) + 4)
    assert np.max(np.abs(pair.sum(axis=1) - 1)) < 1e-12
    assert np.max(np.abs(position.sum(axis=2) - 1)) < 1e-12
    return prior, pair, position, sides, clocks


def log_scores(event, model, audit):
    left, right, glyph, start, end = event
    prior, pair, position, _, _ = model
    shared = pair[0, left] * pair[1, right]
    priors = (prior, position[0, start], position[1, end])
    if audit:
        logs = []
        for law in priors:
            terms = [math.log2(a) + math.log2(b) + math.log2(c)
                     for a, b, c in zip(pair[0, left], pair[1, right], law, strict=True)]
            pivot = max(terms)
            normalizer = pivot + math.log2(math.fsum(2**(term - pivot) for term in terms))
            logs.append(terms[glyph] - normalizer)
        return logs
    masses = shared * np.asarray(priors)
    return np.log2(masses[:, glyph] / masses.sum(axis=1))


def evaluate(lines, index, audit, budget):
    rows, fits, by_group = [], {}, defaultdict(list)
    for fold in range(5):
        training = [line for line in lines if line['fold'] != fold]
        query = [line for line in lines if line['fold'] == fold]
        groups = sorted({line['group'] for line in training})
        assert not set(groups) & {line['group'] for line in query}
        model = fit([event for line in training for event in line['flanks']], audit)
        fits[str(fold)] = dict(groups=groups, sides=model[3].tolist(), clocks=model[4].tolist())
        for line in query:
            terms = {key: [] for key in MEASURES}
            shifted = 0
            for event in line['flanks']:
                if event[-2] == event[-1]:
                    continue
                pooled, start, end = log_scores(event, model, audit)
                for key, value in zip(MEASURES, (start-pooled, end-pooled, end-start), strict=True):
                    terms[key].append(value)
                shifted += 1
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'],
                       glyphs=len(line['events']), shifted=shifted,
                       gains={key: math.fsum(values) for key, values in terms.items()})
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
        contrasts[key] = dict(groups=groups, shifted=sampler(primary, 1221000 + index),
                              all_tail=sampler(groups, 1221000 + index))
    return dict(rows=rows, fits=fits, contrasts=contrasts)


def decide(summaries):
    def passes(name):
        return all(row[name]['mean'] > .005 and row[name]['low'] > 0 for row in summaries.values())

    flags = passes('start_minus_pooled'), passes('end_minus_pooled')
    if any(flags):
        return {(True, True): 'BOTH_POSITION', (True, False): 'START_POSITION', (False, True): 'END_POSITION'}[flags]
    if all(row[key]['low'] >= -.005 and row[key]['high'] <= .005
           for row in summaries.values() for key in MEASURES[:2]):
        return 'EQUIVALENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1221_registration.json')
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
            lines, ready = edge.prepare(frame, view, audit)
            assert saved == dict(original=original, **ready) and ready['ready']
            for line, record in zip(lines, ready['records'], strict=True):
                words, _ = cut(line['events'], audit)
                flanks = list(positions(words, audit))
                assert line['source_index'] == record['source_index']
                assert sum(a != b for _, _, _, a, b in flanks) == record['shifted']
                assert len(flanks) == sum(edge.matched.eligible(a, b) for _, a, b in line['clocks'])
                line['flanks'] = flanks
            result = evaluate(lines, index, audit, budget)
            result['excluded'] = ready['excluded']
            totals[view] = dict(lines=len(lines), glyphs=sum(row['glyphs'] for row in result['rows']),
                                groups=len(ready['shifted_by_group']), shifted=sum(row['shifted'] for row in result['rows']))
            assert totals[view]['shifted'] == ready['shifted']
            summaries[view] = {key: value['shifted']['summary'] for key, value in result['contrasts'].items()}
            all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                edge.matched.compare(result, base.readgz(f'{OUT}/producer/{view}.json.gz'))
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decide(summaries)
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
