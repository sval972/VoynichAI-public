"""Marginalize all placements of the supplied number of tail words."""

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
from tools import E1182 as base, E1192 as address, E1194 as archive, E1198 as position

OUT = 'results/E1204'
CONTRASTS = {'age_minus_full_hidden': (2, 1, 'hidden'), 'age_minus_sep_hidden': (2, 0, 'hidden'),
             'age_minus_full_visible': (2, 1, 'visible'), 'age_minus_full_mask': (2, 1, 'mask')}


def weights(glyphs, initial, hybrid, full, ages, hazard):
    n, cap = len(glyphs), base.AGE_CAP
    emission = np.zeros((n, 3, cap))
    stopping = np.zeros((n, cap))
    space = address.INDEX[base.SPACE]
    for i, glyph in enumerate(glyphs):
        prev = glyphs[i - 1] if i else initial
        emission[i, :, 0] = full[prev, space, glyph]
        stopping[i, 0] = hazard[prev, space, glyph]
        if i > 0:
            emission[i, :, 1] = full[space, prev, glyph]
            stopping[i, 1] = hazard[space, prev, glyph]
        if i > 1:
            idx = glyphs[i - 2], prev, glyph
            emission[i, :, 2:] = full[idx]
            emission[i, 0, 2:7] = hybrid[idx]
            emission[i, 2, 2:7] = [ages[a][idx] for a in position.AGES]
            stopping[i, 2:] = hazard[idx]
    stopping[:, -1] = 1
    return emission * (1 - stopping[:, None, :]), emission * stopping[:, None, :]


def forward(continuing, stopping, k):
    n, models, cap = continuing.shape
    states = np.zeros((models, k + 1, cap))
    states[:, 0, 0] = 1
    scales = np.zeros(models)
    for i in range(n):
        waiting = states[:, :k].copy()
        states.fill(0)
        states[:, :k, 1:] = waiting[:, :, :-1] * continuing[i, :, None, :-1]
        states[:, 1:, 0] = np.einsum('mka,ma->mk', waiting, stopping[i])
        peak = states.max(axis=(1, 2))
        assert np.all(peak > 0)
        states /= peak[:, None, None]
        scales += np.log2(peak)
    assert np.all(states[:, k, 0] > 0)
    return (scales + np.log2(states[:, k, 0])).tolist()


def backward(continuing, stopping, k):
    n, models, cap = continuing.shape
    future = np.zeros((models, k + 1, cap))
    future[:, k, 0] = 1
    scales = np.zeros(models)
    for i in range(n - 1, -1, -1):
        current = np.zeros_like(future)
        current[:, :k] = future[:, 1:, :1] * stopping[i, :, None, :]
        current[:, :k, :-1] += future[:, :k, 1:] * continuing[i, :, None, :-1]
        peak = current.max(axis=(1, 2))
        assert np.all(peak > 0)
        future = current / peak[:, None, None]
        scales += np.log2(peak)
    assert np.all(future[:, 0, 0] > 0)
    return (scales + np.log2(future[:, 0, 0])).tolist()


def frozen_models(original, aged, audit):
    tables = np.asarray(original['tables'])
    hybrid, full = tables[1], tables[2]
    visits, stops = (np.asarray(original[key]) for key in ('visits', 'stops'))
    assert np.all(visits >= stops) and np.all(stops >= 0)
    counts = np.asarray(aged['counts'])
    assert original['groups'] == aged['groups'] and np.all(counts.sum(axis=0) <= visits[:-1, :-1])
    fitted = {age: position.fit_position(cube, hybrid[:-1, :-1], audit)[0] for age, cube in zip(position.AGES, counts)}
    return hybrid, full, fitted, (stops + .5) / (visits + 1)


def evaluate(lines, original, aged, view_index, audit, budget):
    records, by_group = [], defaultdict(list)
    old = {row['source_index']: row for row in aged['rows']}
    assert len(old) == len(lines)
    for fold in range(5):
        model = frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        query = [line for line in lines if line['fold'] == fold]
        assert not set(original['folds'][str(fold)]['groups']) & {line['group'] for line in query}
        for line in query:
            events = line['events']
            k = line['supplied_tail_words']
            assert 0 < k <= len(events) <= base.AGE_CAP * k
            observed = old[line['source_index']]
            assert all(line[key] == observed[key] for key in ('locus', 'group', 'page', 'fold', 'supplied_tail_words'))
            event_hash = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert event_hash == observed['event_sha256'] and observed['events'] == len(events)
            initial = address.INDEX[events[0][0][0]]
            glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
            continuing, stopping = weights(glyphs, initial, *model)
            hidden = (backward if audit else forward)(continuing, stopping, k)
            true_terms = [(stopping if stop else continuing)[i, :, age - 1] for i, (_, age, stop) in enumerate(events)]
            visible = np.log2(true_terms).sum(axis=0).tolist()
            assert max(abs(x - (y + observed['stop_bits'])) for x, y in zip(visible, observed['glyph_bits'])) < 2e-8
            mask = [v - h for v, h in zip(visible, hidden)]
            assert max(mask) < 2e-8 and max(hidden) < 2e-8
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'], words=k,
                       glyphs=len(events), event_sha256=event_hash, hidden=hidden, visible=visible, mask=mask)
            records.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key, (hi, lo, field) in CONTRASTS.items():
        groups = [dict(group=g, glyphs=sum(r['glyphs'] for r in rs), gain_bits=math.fsum(r[field][hi] - r[field][lo] for r in rs))
                  for g, rs in sorted(by_group.items())]
        contrasts[key] = dict(groups=groups, bootstrap=sampler(groups, 1204000 + view_index))
    return dict(records=records, contrasts=contrasts)


def compare(result, saved):
    base.near(result['records'], saved['records'], 'records')
    for name, record in result['contrasts'].items():
        old = saved['contrasts'][name]
        base.near(record['bootstrap'], old['bootstrap'], 'bootstrap')
        for a, b in zip(record['groups'], old['groups'], strict=True):
            assert a['group'] == b['group'] and a['glyphs'] == b['glyphs']
            assert abs(a['gain_bits'] - b['gain_bits']) < 2e-8


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1204_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        previous = base.load(f'{OUT}/producer_complete.json')
        for path, digest in previous['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries = [], {}, {}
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
            original = read(f'results/E1193/{phase}/{view}.json.gz')
            aged = read(f'results/E1198/{phase}/{view}.json.gz')
            assert excluded == original['excluded']
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert (len(lines), len({r['group'] for r in lines}), sum(len(r['events']) for r in lines)) == expected
            result = evaluate(lines, original, aged, i, audit, budget)
            result['excluded'] = excluded
            summaries[view] = {name: r['bootstrap']['summary'] for name, r in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                saved = base.readgz(f'{OUT}/producer/{view}.json.gz')
                assert result['excluded'] == saved['excluded']
                compare(result, saved)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        assert set(consumed) == set(allowed)
        primary = [v['age_minus_full_hidden'] for v in summaries.values()]
        outcome = 'POSITION_ADVANTAGE_WITH_SPACES_HIDDEN' if all(v['mean'] > .005 and v['low'] > 0 for v in primary) else 'MISSED'
        if audit:
            base.near(summaries, previous['summaries'], 'summaries')
            assert outcome == previous['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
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
