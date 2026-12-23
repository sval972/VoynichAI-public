"""Matched interior-cut control for the endpoint-conditioned directional test."""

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
from src.statistics.endpoint_conditioning import EndpointWords, endpoint_spectrum
from tools import E1205 as count_model, E1230 as directional

base, address = directional.base, directional.address
opened = directional.opened
SALT = 'E1235-interior-length-order-v1'
OUT = 'results/E1235'
METRICS = ('placement', 'control_reverse', 'original_reverse', 'forward_original', 'reverse_original')


def word_lengths(line, audit):
    if audit:
        tail = [age for _, age, stop in line['events'] if stop]
    else:
        ends = [0, *(i for i, (_, _, stop) in enumerate(line['events'], 1) if stop)]
        tail = [b-a for a, b in zip(ends, ends[1:])]
    lengths = [line['actual_first'], *tail]
    assert sum(lengths) == len(line['glyphs']) and len(tail) == line['supplied_tail_words']
    assert all(length >= 1 for length in lengths)
    return lengths


def permute_lengths(lengths, witness, group, source_index, audit):
    identity = [SALT, witness, group, source_index]
    interior = lengths[1:-1]
    keys = [(hashlib.sha256(json.dumps([*identity, i], separators=(',', ':'), ensure_ascii=True).encode()).digest(), i)
            for i in range(len(interior))]
    if audit:
        ranks = [sum(other < key for other in keys) for key in keys]
        new = [0]*len(interior)
        for i, rank in enumerate(ranks):
            new[rank] = interior[i]
    else:
        new = [interior[i] for _, i in sorted(keys)]
    return [lengths[0], *new, lengths[-1]]


def assigned_events(glyphs, lengths, audit):
    words = []
    cursor = 0
    for length in lengths:
        words.append([address.STATES[i] for i in glyphs[cursor:cursor+length]])
        cursor += length
    assert cursor == len(glyphs)
    return list(base.events(words, audit))


def control_line(line, witness, audit):
    original = word_lengths(line, audit)
    lengths = permute_lengths(original, witness, line['group'], line['source_index'], audit)
    assert sorted(lengths) == sorted(original) and lengths[0] == original[0] and lengths[-1] == original[-1]
    mirrored = line['glyphs'][::-1]
    forward = dict(line, events=assigned_events(line['glyphs'], lengths, audit))
    reverse = dict(line, glyphs=mirrored, actual_first=lengths[-1], events=assigned_events(mirrored, lengths[::-1], audit))
    return forward, reverse, lengths != original


def prepare(frame, counts, archived, witness, audit):
    lines, excluded = opened.prepare(frame, counts, audit)
    assert excluded == archived['excluded']
    old = {row['source_index']: row for row in archived['rows']}
    assert len(lines) == len(old)
    pairs = []
    for row in lines:
        record = old[row['source_index']]
        assert all(row[key] == record[key] for key in ('group', 'fold'))
        assert 3 <= len(row['glyphs']) == record['glyphs'] <= 512
        pairs.append(control_line(row, witness, audit))
    changed = [forward for forward, _, flag in pairs if flag]
    fitting = [sum(row['fold'] != fold for row in changed) for fold in range(5)]
    n_groups = len({row['group'] for row in changed})
    support = dict(lines=len(changed), groups=n_groups, fitting=fitting,
                   passes=len(changed) >= 100 and n_groups >= 15 and min(fitting) >= 60)
    return pairs, excluded, support


def spectra(line, model, endpoints, audit):
    glyphs = line['glyphs']
    n = len(glyphs)
    cont, stop = opened.spaces.weights(glyphs, 0, *model)
    opening = opened.opening_weights(glyphs, model, cont, stop, audit)
    weights = opened.segments(cont[:, 1:2], stop[:, 1:2], audit)
    full = opened.suffix_spectra(weights, opening)[0][0] if audit else opened.prefix_spectrum(weights, opening)[0]
    mass = endpoint_spectrum(endpoints, n, tuple(glyphs[:2]), tuple(glyphs[-2:]), audit)
    valid = n <= np.arange(3, n+1)*endpoints.cap
    assert len(full) == n-1 and np.isneginf(full[-1])
    assert np.array_equal(np.isfinite(full[:-1]), valid)
    assert np.array_equal(mass > 0, valid) and np.all(np.isfinite(mass)) and np.all(mass <= 1.+1e-12)
    with np.errstate(divide='ignore'):
        edge = np.log(mass)
    assert np.all(full[:-1] <= edge+1e-8)
    if n <= 4:
        np.testing.assert_allclose(full[:-1], edge, rtol=0, atol=1e-8)
    return np.pad(np.stack((full[:-1], edge)), ((0, 0), (2, 0)), constant_values=-np.inf)


def evaluate(pairs, counts, archived, excluded, support, index, audit, budget):
    assert support['passes']
    old_groups = {row['group']: row for row in archived['groups']}
    count_groups = {row['group']: row for row in counts['groups']}
    assert old_groups.keys() == count_groups.keys()
    mu = {row['fold']: Fraction(row['mu']) for row in counts['count_fits']}
    groups, rows = [], []
    for fold in range(5):
        fitting = [pair for pair in pairs if pair[0]['fold'] != fold]
        assert {pair[0]['group'] for pair in fitting} == {g for g, row in count_groups.items() if row['fold'] != fold}
        assert mu[fold] == Fraction(sum(pair[0]['supplied_tail_words']-2 for pair in fitting), len(fitting))
        fits = []
        for direction in (0, 1):
            tables, hazard, _, _ = address.fit([pair[direction] for pair in fitting], audit)
            full = tables[2]
            ages = {age: full[:-1, :-1] for age in opened.spaces.position.AGES}
            fits.append(((full, full, ages, hazard), EndpointWords(full, hazard, base.AGE_CAP, audit)))
        by_group = defaultdict(list)
        for forward, reverse, changed in pairs:
            if forward['fold'] != fold:
                continue
            identity = {key: forward[key] for key in ('source_index', 'group', 'fold')}
            identity.update(glyphs=len(forward['glyphs']), changed=changed)
            rows.append(identity)
            scores = [spectra(line, *fit, audit) for line, fit in zip((forward, reverse), fits, strict=True)]
            by_group[forward['group']].append((identity, np.concatenate(scores)))
            budget()
        for group, records in sorted(by_group.items()):
            lf, ef, lr, er = count_model.gamma_group([scores for _, scores in records], mu[fold], audit, budget)
            assert lf <= ef+1e-8 and lr <= er+1e-8
            old = old_groups[group]
            n = sum(row['glyphs'] for row, _ in records)
            assert n == old['glyphs'] and len(records) == old['lines']
            forward, reverse = lf-ef, lr-er
            of, orev = old['word_conditional']
            cr, orig = reverse-forward, orev-of
            assert math.isclose(orig, old['gains']['word'], rel_tol=0, abs_tol=1e-10)
            values = (orig-cr, cr, orig, of-forward, orev-reverse)
            groups.append(dict(group=group, glyphs=n, lines=len(records), control_joint=[lf, lr],
                               control_endpoints=[ef, er], original_conditional=[of, orev],
                               gains=dict(zip(METRICS, values, strict=True))))
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['glyphs'], gain_bits=row['gains'][name]) for row in groups],
                               1235000 + index) for name in METRICS}
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == archived['totals']
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals, excluded=excluded, support=support)


def decision(summaries):
    primary = [row['placement'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in primary):
        return 'CUT_PLACEMENT_CONTRIBUTES'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in primary):
        return 'CONTROL_STRENGTHENS_ASYMMETRY'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in primary):
        return 'DIRECTIONAL_GAIN_EQUIVALENT'
    return 'UNRESOLVED'



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1235_registration.json')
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
        assert time.monotonic() - start < 900 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prepared, supports = [], {}
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            counts, archived = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1205', 'E1234')]
            pairs, excluded, support = prepare(frame, counts, archived, view, audit)
            supports[view] = support
            prepared.append((index, view, pairs, counts, archived, excluded, support))
        sufficient = all(support['passes'] for support in supports.values())
        for index, view, pairs, counts, archived, excluded, support in prepared:
            if sufficient:
                result = evaluate(pairs, counts, archived, excluded, support, index, audit, budget)
            else:
                result = dict(support=support, excluded=excluded, contrasts={}, totals=archived['totals'])
            totals[view] = result['totals']
            summaries[view] = {name: item['summary'] for name, item in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries) if sufficient else 'UNASSESSABLE_CUT_SUPPORT'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals'] and supports == producer['support']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, support=supports, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
