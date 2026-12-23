"""Decode exact line spacing masks without supplying the recorded count."""

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1204 as spaces
from tools.E1204 import address, archive, base
from tools.E1226 import LOG2, MODELS

OUT = 'results/E1227'
TIE = 1e-10


def segment_weights(continuing, stopping, audit):
    n, cap = continuing.shape
    out = np.full((n, min(n, cap)), -np.inf)
    with np.errstate(divide='ignore'):
        cont, stop = np.log(continuing), np.log(stopping)
    for start in range(n):
        width = min(n-start, cap)
        step = np.arange(width)
        if audit:
            prefix = 0.0
            for i in range(width):
                out[start, i] = prefix + stop[start+i, i]
                prefix += cont[start+i, i]
        else:
            before = np.r_[0.0, np.cumsum(cont[start+step[:-1], step[:-1]])]
            out[start, :width] = before + stop[start+step, step]
    return out


def prefix_lattice(segments):
    n, cap = segments.shape
    total = np.full((n+1, n+1), -np.inf)
    best = np.full_like(total, -np.inf)
    second = np.full_like(total, -np.inf)
    pointer = np.full(total.shape, -1, dtype=np.int32)
    total[0, 0] = best[0, 0] = 0
    for start in range(n):
        ends = np.arange(start+1, min(n, start+cap)+1)
        weights = segments[start, :len(ends), None]
        candidate = weights + best[start, :-1]
        incumbent = best[ends, 1:]
        runner = np.maximum(np.minimum(incumbent, candidate), weights + second[start, :-1])
        second[ends, 1:] = np.maximum(second[ends, 1:], runner)
        pointer[ends, 1:] = np.where(candidate > incumbent, start, pointer[ends, 1:])
        best[ends, 1:] = np.maximum(incumbent, candidate)
        total[ends, 1:] = np.logaddexp(total[ends, 1:], weights + total[start, :-1])
    return total[n], best[n], second[n], pointer


def suffix_lattice(segments):
    n, cap = segments.shape
    total = np.full((n+1, n+1), -np.inf)
    best = np.full_like(total, -np.inf)
    second = np.full_like(total, -np.inf)
    pointer = np.full(total.shape, -1, dtype=np.int32)
    total[n, 0] = best[n, 0] = 0
    for start in range(n-1, -1, -1):
        ends = np.arange(start+1, min(n, start+cap)+1)
        weights = segments[start, :len(ends), None]
        candidates = weights + best[ends, :-1]
        runners = weights + second[ends, :-1]
        top = np.argmax(candidates, axis=0)
        best[start, 1:] = candidates[top, np.arange(n)]
        pointer[start, 1:] = ends[top]
        second[start, 1:] = np.partition(np.vstack((candidates, runners)), -2, axis=0)[-2]
        total[start, 1:] = np.logaddexp.reduce(weights + total[ends, :-1], axis=0)
    return total[0], best[0], second[0], pointer


def trace(pointer, count, audit):
    n = len(pointer)-1
    current, terminal = (0, n) if audit else (n, 0)
    cuts = []
    for remaining in range(count, 0, -1):
        nxt = int(pointer[current, remaining])
        assert (current < nxt <= n) if audit else (0 <= nxt < current)
        if nxt != terminal:
            cuts.append(nxt)
        current = nxt
    assert current == terminal and len(cuts) == count-1
    return cuts if audit else cuts[::-1]


def decode(segments, log_counts, audit):
    total, best, second, pointer = (suffix_lattice if audit else prefix_lattice)(segments)
    log_counts = np.asarray([value if value is not None else -np.inf for value in log_counts]) * LOG2
    assert len(log_counts) == len(total)-2 and abs(float(np.logaddexp.reduce(log_counts))) < 1e-9
    compatible = np.isfinite(log_counts)
    assert np.array_equal(compatible, np.isfinite(total[2:]))
    weights = np.full_like(best, -np.inf)
    weights[2:][compatible] = log_counts[compatible] - total[2:][compatible]
    ranked = best + weights
    count = int(np.argmax(ranked))
    highest = float(ranked[count])
    assert count >= 2 and math.isfinite(highest) and highest < 2e-8
    others = ranked.copy()
    others[count] = second[count] + weights[count]
    runner = float(others.max())
    assert highest >= runner - 1e-12
    tied = highest - runner <= TIE
    return dict(log_top=highest/LOG2, log_runner=runner/LOG2 if math.isfinite(runner) else None,
                tied=tied, count=None if tied else count, cuts=None if tied else trace(pointer, count, audit)), total


def score_mask(decoded, true, segments, total, observed):
    n, count = len(segments), len(true)+1
    boundaries = [0, *true, n]
    joint = math.fsum(segments[a, b-a-1] for a, b in zip(boundaries, boundaries[1:]))
    within = (joint - total[count])/LOG2
    assert abs(within - observed['within_count']) < 2e-8
    assert abs(within + observed['count'] - observed['mask']) < 2e-8
    assert decoded['log_top'] + 2e-8 >= observed['mask']
    exact = decoded['cuts'] == true
    if observed['mask'] > -1 + TIE/LOG2:
        assert exact
    if exact:
        assert abs(decoded['log_top'] - observed['mask']) < 2e-8
    unique = not decoded['tied']
    return dict(decoded, exact=exact, count_exact=decoded['count'] == count,
                false_cuts=len(set(decoded['cuts']) - set(true)) if unique else None,
                missed_cuts=len(set(true) - set(decoded['cuts'])) if unique else None)


def evaluate(lines, original, aged, spectra, posterior, index, audit, budget):
    sources = {r['source_index']: r for r in aged['rows']}
    coeffs = {r['source_index']: r for r in spectra['records']}
    masks = {r['source_index']: r for r in posterior['rows']}
    assert len(lines) == len(sources) == len(coeffs) == len(masks)
    rows, by_group = [], defaultdict(list)
    for fold in range(5):
        fit = original['folds'][str(fold)]
        model = spaces.frozen_models(fit, aged['fits'][str(fold)], audit)
        query = [line for line in lines if line['fold'] == fold]
        assert not set(fit['groups']) & {line['group'] for line in query}
        for line in query:
            key, events = line['source_index'], line['events']
            source, counts, obs = sources[key], coeffs[key], masks[key]
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert all(row['event_sha256'] == digest and row['group'] == line['group'] and row['locus'] == line['locus']
                       for row in (source, counts, obs))
            assert source['fold'] == fold and source['events'] == len(events) == obs['glyphs'] == counts['glyphs']
            initial = address.INDEX[events[0][0][0]]
            glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
            continuing, stopping = spaces.weights(glyphs, initial, *model)
            predictions = {}
            for name, column in MODELS.items():
                expected = counts['log_coefficients_by_count']
                assert len(expected) == 3 and len(expected[column]) == len(events)-1
                segments = segment_weights(continuing[:, column], stopping[:, column], audit)
                decoded, total = decode(segments, obs['scores'][name]['log_count_probabilities'], audit)
                np.testing.assert_allclose(total[2:], [x if x is not None else -np.inf for x in expected[column]],
                                           rtol=0, atol=2e-8)
                true = [i for i, (_, _, stop) in enumerate(events[:-1], 1) if stop]
                assert len(true)+1 == obs['words'] == counts['original_count_audit_only'] == line['supplied_tail_words']
                predictions[name] = score_mask(decoded, true, segments, total, obs['scores'][name])
            row = dict(source_index=key, group=line['group'], locus=line['locus'], glyphs=len(events),
                       event_sha256=digest, predictions=predictions, true_cuts=true)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    group_rows = [dict(group=g, glyphs=len(rs), gain_bits=sum(int(r['predictions']['age_sep']['exact']) -
                  int(r['predictions']['pooled_full']['exact']) for r in rs)) for g, rs in sorted(by_group.items())]
    totals = {}
    for name in MODELS:
        predictions = [row['predictions'][name] for row in rows]
        totals[name] = {key: sum(row[key] for row in predictions) for key in ('exact', 'count_exact', 'tied')}
        totals[name].update({key: sum(row[key] for row in predictions if not row['tied']) for key in ('false_cuts', 'missed_cuts')})
    scope = dict(lines=len(rows), groups=len(by_group), glyphs=sum(row['glyphs'] for row in rows))
    return dict(rows=rows, groups=group_rows, exact_gain=sampler(group_rows, 1227000 + index), totals=totals, scope=scope)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1227_registration.json')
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
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            prior = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198', 'E1205', 'E1226')]
            lines, excluded = base.project(frame, audit)
            assert excluded == prior[-1]['excluded'] == prior[-2]['excluded']
            result = evaluate(lines, *prior, index, audit, budget)
            result['excluded'] = excluded
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert tuple(result['scope'][key] for key in ('lines', 'groups', 'glyphs')) == expected
            totals[view] = result['totals']
            summaries[view] = result['exact_gain']['summary']
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = 'EXACT_MASK_GAIN' if all(row['mean'] > .02 and row['low'] > 0 for row in summaries.values()) else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
