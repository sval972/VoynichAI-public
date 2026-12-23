"""Score exact individual space probabilities under frozen word-count laws."""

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

OUT = 'results/E1225'
MODELS = ('uniform', 'pooled_full', 'age_sep')
CONTRASTS = {'age_minus_full': (2, 1), 'age_minus_uniform': (2, 0), 'full_minus_uniform': (1, 0)}


def sum_log(values, axis):
    return np.logaddexp.reduce(values, axis=axis)


def glyph_lattice(cont, stop, k):
    n, models, cap = cont.shape
    forward = np.full((n+1, models, k+1, cap), -np.inf)
    forward[0, :, 0, 0] = 0
    for i in range(n):
        waiting = forward[i, :, :k]
        forward[i+1, :, :k, 1:] = waiting[:, :, :-1] + cont[i, :, None, :-1]
        forward[i+1, :, 1:, 0] = sum_log(waiting + stop[i, :, None, :], 2)
    marginal = forward[-1, :, k, 0]
    future = np.full((models, k+1, cap), -np.inf)
    future[:, k, 0] = 0
    gaps = np.full((n-1, models, 2), -np.inf)
    for i in range(n-1, -1, -1):
        after_stop = stop[i, :, None, :] + future[:, 1:, :1]
        after_cont = cont[i, :, None, :-1] + future[:, :k, 1:]
        if i < n-1:
            waiting = forward[i, :, :k]
            gaps[i, :, 0] = sum_log((waiting[:, :, :-1] + after_cont).reshape(models, -1), 1)
            gaps[i, :, 1] = sum_log((waiting + after_stop).reshape(models, -1), 1)
        future = np.full_like(future, -np.inf)
        future[:, :k] = after_stop
        future[:, :k, :-1] = np.logaddexp(future[:, :k, :-1], after_cont)
    np.testing.assert_allclose(future[:, 0, 0], marginal, rtol=0, atol=1e-9)
    return marginal, gaps


def segment_lattice(cont, stop, k):
    n, models, cap = cont.shape
    segments = np.full((n, min(n, cap), models), -np.inf)
    for start in range(n):
        width = min(n-start, cap)
        offsets = np.arange(width)
        before = np.vstack((np.zeros((1, models)),
                            np.cumsum(cont[start+offsets[:-1], :, offsets[:-1]], axis=0)))
        segments[start, :width] = before + stop[start+offsets, :, offsets]
    prefix = np.full((n+1, k+1, models), -np.inf)
    suffix = np.full_like(prefix, -np.inf)
    prefix[0, 0] = suffix[n, 0] = 0
    for start in range(n):
        ends = np.arange(start+1, min(start+cap, n)+1)
        transitions = segments[start, :len(ends), None, :] + prefix[start, :k]
        prefix[ends, 1:] = np.logaddexp(prefix[ends, 1:], transitions)
    for start in range(n-1, -1, -1):
        ends = np.arange(start+1, min(start+cap, n)+1)
        suffix[start, 1:] = sum_log(segments[start, :len(ends), None, :] + suffix[ends, :k], 0)
    marginal = prefix[n, k]
    np.testing.assert_allclose(suffix[0, k], marginal, rtol=0, atol=1e-9)
    gaps = np.full((n-1, models, 2), -np.inf)
    for gap in range(1, n):
        gaps[gap-1, :, 1] = sum_log(prefix[gap, 1:k] + suffix[gap, k-1:0:-1], 0)
    for start in range(n-1):
        ends = np.arange(start+2, min(start+cap, n)+1)
        # Each mask with no cut at a gap has exactly one segment covering it.
        terms = segments[start, 1:1+len(ends)] + sum_log(prefix[start, :k] + suffix[ends, k-1::-1], 1)
        for end, mass in zip(ends, terms, strict=True):
            gaps[start:end-1, :, 0] = np.logaddexp(gaps[start:end-1, :, 0], mass)
    return marginal, gaps


def probabilities(continuing, stopping, k, audit):
    n, models, cap = continuing.shape
    assert continuing.shape == stopping.shape and 1 <= k <= n <= k*cap
    # Prepend the uniform legal-mask reference.
    uniform_cont = np.zeros((n, 1, cap))
    uniform_cont[:, :, -1] = -np.inf
    with np.errstate(divide='ignore'):
        cont = np.concatenate((uniform_cont, np.log(continuing)), axis=1)
        stop = np.concatenate((np.zeros_like(uniform_cont), np.log(stopping)), axis=1)
    marginal, gaps = (segment_lattice if audit else glyph_lattice)(cont, stop, k)
    assert marginal.shape == (models+1,) and np.all(np.isfinite(marginal))
    normalizer = sum_log(gaps, 2)
    np.testing.assert_allclose(normalizer, np.broadcast_to(marginal, normalizer.shape), rtol=0, atol=1e-8)
    logs = gaps - normalizer[:, :, None]
    np.testing.assert_allclose(np.exp(logs[:, :, 1]).sum(axis=0), np.full(models+1, k-1), rtol=0, atol=1e-8)
    return marginal/math.log(2), logs/math.log(2)


def read_score(events, continuing, stopping, logs, marginal, old, aged):
    truth = np.asarray([stop for _, _, stop in events[:-1]], dtype=int)
    true_mass = logs[np.arange(len(truth)), :, truth]
    assert np.all(np.isfinite(true_mass)) and np.max(true_mass) <= 1e-12
    path = np.stack([(stopping if stop else continuing)[i, :, age-1]
                     for i, (_, age, stop) in enumerate(events)])
    visible = np.log2(path).sum(axis=0)
    np.testing.assert_allclose(visible, np.asarray(aged['glyph_bits'])[1:] + aged['stop_bits'], rtol=0, atol=2e-8)
    np.testing.assert_allclose(marginal[1:], old['hidden'][1:], rtol=0, atol=2e-8)
    np.testing.assert_allclose(visible-marginal[1:], old['mask'][1:], rtol=0, atol=2e-8)
    cuts = true_mass[truth == 1].sum(axis=0).tolist()
    noncuts = true_mass[truth == 0].sum(axis=0).tolist()
    return dict(cuts=int(truth.sum()), noncuts=int((1-truth).sum()),
                cut_scores=cuts, noncut_scores=noncuts,
                marginal=marginal.tolist(), mask=[-float(marginal[0]), *(visible-marginal[1:]).tolist()],
                cut_mask=truth.tolist(),
                gap_log_probabilities=[[[float(v) if np.isfinite(v) else None for v in pair] for pair in gap] for gap in logs])


def evaluate(lines, original, aged, visible, index, audit, budget):
    lookup = [{row['source_index']: row for row in entry['rows' if i == 0 else 'records']}
              for i, entry in enumerate((aged, visible))]
    assert all(len(mapping) == len(lines) for mapping in lookup)
    rows, by_group = [], defaultdict(list)
    for fold in range(5):
        fit = original['folds'][str(fold)]
        model = spaces.frozen_models(fit, aged['fits'][str(fold)], audit)
        query = [line for line in lines if line['fold'] == fold]
        assert not set(fit['groups']) & {line['group'] for line in query}
        for line in query:
            k = line['supplied_tail_words']
            key, events = line['source_index'], line['events']
            source, old = (mapping[key] for mapping in lookup)
            assert all(source[field] == old[field] == line[field] for field in ('group', 'locus'))
            assert source['fold'] == fold and old['words'] == k and old['glyphs'] == len(events)
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert source['event_sha256'] == old['event_sha256'] == digest
            initial = address.INDEX[events[0][0][0]]
            glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
            cont, stop = (factors[:, 1:, :] for factors in spaces.weights(glyphs, initial, *model))
            marginal, logs = probabilities(cont, stop, k, audit)
            scored = read_score(events, cont, stop, logs, marginal, old, source)
            assert scored['cuts'] == k-1
            row = dict(source_index=key, group=line['group'], locus=line['locus'], glyphs=len(events),
                       words=k, event_sha256=digest, **scored)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    effects = {}
    for name, (hi, lo) in CONTRASTS.items():
        groups = []
        for group, records in sorted(by_group.items()):
            parts = {label: math.fsum(r[f'{label}_scores'][hi] - r[f'{label}_scores'][lo] for r in records)
                     for label in ('cut', 'noncut')}
            groups.append(dict(group=group, glyphs=sum(r['cuts']+r['noncuts'] for r in records),
                               gain_bits=sum(parts.values()), contributions=parts))
        effects[name] = dict(groups=groups, bootstrap=sampler(groups, 1225000 + index))
    totals = dict(lines=len(rows), groups=len(by_group), glyphs=sum(r['glyphs'] for r in rows),
                  cuts=sum(r['cuts'] for r in rows), noncuts=sum(r['noncuts'] for r in rows),
                  cut_scores={m: math.fsum(r['cut_scores'][i] for r in rows) for i, m in enumerate(MODELS)},
                  noncut_scores={m: math.fsum(r['noncut_scores'][i] for r in rows) for i, m in enumerate(MODELS)})
    return dict(rows=rows, totals=totals, contrasts=effects)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1225_registration.json')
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
            original, aged, visible = [read(f'results/{study}/{phase}/{view}.json.gz')
                                       for study in ('E1193', 'E1198', 'E1204')]
            lines, excluded = base.project(frame, audit)
            assert excluded == visible['excluded']
            result = evaluate(lines, original, aged, visible, index, audit, budget)
            result['excluded'] = excluded
            totals[view] = result['totals']
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert tuple(totals[view][key] for key in ('lines', 'groups', 'glyphs')) == expected
            summaries[view] = {key: value['bootstrap']['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        passed = all(view['age_minus_full']['mean'] > .005 and view['age_minus_full']['low'] > 0 for view in summaries.values())
        outcome = 'SPACE_LOCATION_ADVANTAGE' if passed else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome']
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
