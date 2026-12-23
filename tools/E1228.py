"""Score full unspaced lines without providing the recorded opening."""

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
from tools import E1204 as spaces
from tools.E1204 import address, archive, base
from tools.E1226 import LOG2, MODELS, outside_posteriors

OUT = 'results/E1228'


def codebook_check():
    units = base.UNITS
    collisions = sorted((a, b) for a in units for b in units if a != b and b.startswith(a))
    assert len(units) == len(set(units)) and collisions == [('s', 'sh')]
    assert all(unit and not unit.startswith('h') for unit in units)
    return dict(size=len(units), proper_prefix_pairs=[list(pair) for pair in collisions], h_can_start_unit=False)


def decode_stream(text, audit):
    if not audit:
        result = base.segment(text)
        assert result
        return result
    viable = {len(text): None}
    for i in range(len(text)-1, -1, -1):
        options = [unit for unit in base.UNITS if text.startswith(unit, i) and i+len(unit) in viable]
        assert len(options) <= 1
        if options:
            viable[i] = options[0]
    cursor, result = 0, []
    while cursor < len(text):
        unit = viable[cursor]
        result.append(unit)
        cursor += len(unit)
    assert result
    return result


def opening_weights(glyphs, model, cont, stop, audit):
    _, full, _, hazard = model
    space = address.INDEX[base.SPACE]
    first = glyphs[0]
    weights = full[:space, space, first]
    h = hazard[:space, space, first]
    initial_continue = float(np.mean(weights*(1-h)))
    initial_stop = float(np.mean(weights*h))
    if audit:
        initial_continue = math.fsum(float(p*(1-q)) for p, q in zip(weights, h, strict=True))/space
        initial_stop = math.fsum(float(p*q) for p, q in zip(weights, h, strict=True))/space
    assert initial_continue > 0 and initial_stop > 0
    width = min(len(glyphs), cont.shape[2])
    ages = np.arange(1, width)
    with np.errstate(divide='ignore'):
        log_continue = np.log(cont[ages, 1, ages])
        log_stop = np.log(stop[ages, 1, ages])
    prior = math.log(initial_continue) + np.r_[0., np.cumsum(log_continue[:-1])]
    return np.r_[math.log(initial_stop), prior + log_stop] if width > 1 else np.asarray([math.log(initial_stop)])


def segments(continuing, stopping, audit):
    n, models, cap = continuing.shape
    result = np.full((n, min(n, cap), models), -np.inf)
    with np.errstate(divide='ignore'):
        cont, stop = np.log(continuing), np.log(stopping)
    for start in range(1, n):
        width = min(n-start, cap)
        if audit:
            before = np.zeros(models)
            for offset in range(width):
                result[start, offset] = before + stop[start+offset, :, offset]
                before += cont[start+offset, :, offset]
        else:
            j = np.arange(width)
            before = np.vstack((np.zeros((1, models)), np.cumsum(cont[start+j[:-1], :, j[:-1]], axis=0)))
            result[start, :width] = before + stop[start+j, :, j]
    return result


def prefix_spectrum(weights, opening):
    n, cap, models = weights.shape
    f = np.full((n+1, n+1, models), -np.inf)
    f[1:len(opening)+1, 0] = opening[:, None]
    for start in range(1, n):
        ends = np.arange(start+1, min(start+cap, n)+1)
        f[ends, 1:] = np.logaddexp(f[ends, 1:], weights[start, :len(ends), None] + f[start, :-1])
    return f[n, 2:].T


def suffix_spectra(weights, opening):
    n, cap, models = weights.shape
    f = np.full((n+1, n+1, models), -np.inf)
    f[n, 0] = 0
    for start in range(n-1, 0, -1):
        ends = np.arange(start+1, min(start+cap, n)+1)
        f[start, 1:] = np.logaddexp.reduce(weights[start, :len(ends), None] + f[ends, :-1], axis=0)
    weighted = opening[:, None, None] + f[1:len(opening)+1, 2:]
    return np.logaddexp.reduce(weighted, axis=0).T, weighted


def line_spectra(glyphs, model, actual_first, audit):
    cont, stop = spaces.weights(glyphs, 0, *model)
    opening = opening_weights(glyphs, model, cont, stop, audit)
    weights = segments(cont[:, 1:], stop[:, 1:], audit)
    if audit:
        full, all_first = suffix_spectra(weights, opening)
        restricted = all_first[actual_first-1].T
    else:
        full = prefix_spectrum(weights, opening)
        only_recorded = np.full_like(opening, -np.inf)
        only_recorded[actual_first-1] = opening[actual_first-1]
        restricted = prefix_spectrum(weights, only_recorded)
    assert np.all(restricted <= full + 1e-8)
    return full, restricted, opening[actual_first-1]


def prepare(frame, previous, audit):
    lines, excluded = base.project(frame, audit)
    assert previous['excluded'] == excluded
    lookup = {row['source_index']: row for row in previous['records']}
    raw = {row['source_index']: row for row in frame}
    assert len(lookup) == len(lines)
    for line in lines:
        key = line['source_index']
        old = lookup[key]
        assert all(line[field] == old[field] for field in ('group', 'locus'))
        text = raw[key]['line']
        stream = ''.join(text.split(' '))
        glyphs = decode_stream(stream, audit)
        assert ''.join(glyphs) == stream
        first = base.segment(text.split(' ', 1)[0], audit)
        events = line['events']
        assert glyphs == first + [cell[2] for cell, _, _ in events]
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old['event_sha256'] and len(events) == old['glyphs']
        assert line['supplied_tail_words'] == old['original_count_audit_only']
        line.update(glyphs=[address.INDEX[glyph] for glyph in glyphs], actual_first=len(first), event_sha256=digest,
                    old_coefficients=old['log_coefficients_by_count'])
    return lines, excluded


def leaf_scores(group, records, mu, audit):
    evidence, count_posterior = [None]*2, [None]*2
    for m in range(2):
        evidence[m], count_posterior[m] = outside_posteriors([row['full'][m] for row in records], mu, audit)
    rows = []
    for i, row in enumerate(records):
        first_posteriors = {}
        for m, name in enumerate(MODELS):
            full, restricted = row['full'][m], row['restricted'][m]
            positive = np.isfinite(restricted)
            mass = np.logaddexp.reduce(count_posterior[m][i][positive] + restricted[positive] - full[positive])
            assert math.isfinite(mass) and mass <= 1e-8
            first_posteriors[name] = float(mass/LOG2)
        rows.append(dict(row['identity'], log_recorded_first=first_posteriors,
                         common_opening_log=float(row['opening']/LOG2)))
    group_row = dict(group=group, lines=len(rows), glyphs=sum(row['glyphs'] for row in rows),
                     log_evidence=dict(zip(MODELS, (float(p/LOG2) for p in evidence), strict=True)),
                     gain_bits=(evidence[1]-evidence[0])/LOG2)
    return rows, group_row


def evaluate(lines, original, aged, previous, index, audit, budget):
    mu = {row['fold']: Fraction(row['mu']) for row in previous['count_fits']}
    group_archive = {row['group']: row for row in previous['groups']}
    rows, group_rows = [], []
    for fold in range(5):
        fitted = original['folds'][str(fold)]
        model = spaces.frozen_models(fitted, aged['fits'][str(fold)], audit)
        query = [line for line in lines if line['fold'] == fold]
        training = [line for line in lines if line['fold'] != fold]
        assert set(fitted['groups']) == {line['group'] for line in training}
        assert mu[fold] == Fraction(sum(line['supplied_tail_words']-2 for line in training), len(training))
        by_group = defaultdict(list)
        for line in query:
            full, restricted, opening = line_spectra(line['glyphs'], model, line['actual_first'], audit)
            old = line['old_coefficients']
            assert len(old) == 3 and len(old[1]) == len(old[2]) == len(line['events'])-1
            for m, column in enumerate(MODELS.values()):
                expected = [x if x is not None else -np.inf for x in old[column]]
                n = len(expected)
                np.testing.assert_allclose(restricted[m, :n]-opening, expected, rtol=0, atol=2e-8)
                assert not np.any(np.isfinite(restricted[m, n:]))
            identity = {key: line[key] for key in ('source_index', 'locus', 'group', 'event_sha256')}
            identity.update(glyphs=len(line['glyphs']), tail_glyphs=len(line['events']), actual_first=line['actual_first'])
            by_group[line['group']].append(dict(identity=identity, full=full, restricted=restricted, opening=opening))
            budget()
        for group, records in sorted(by_group.items()):
            old = group_archive[group]
            assert old['fold'] == fold and old['lines'] == len(records)
            assert old['glyphs'] == sum(row['identity']['tail_glyphs'] for row in records)
            scored, result = leaf_scores(group, records, mu[fold], audit)
            rows.extend(scored)
            group_rows.append(result)
            budget()
    assert len(group_rows) == len(group_archive)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    group_rows.sort(key=lambda row: row['group'])
    gain = sampler(group_rows, 1228000 + index)
    medians = {name: float(np.median(np.exp2([row['log_recorded_first'][name] for row in rows]))) for name in MODELS}
    totals = dict(lines=len(rows), groups=len(group_rows), tail_glyphs=sum(row['tail_glyphs'] for row in rows),
                  glyphs=sum(row['glyphs'] for row in rows))
    return dict(rows=rows, groups=group_rows, gain=gain, medians=medians, totals=totals)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1228_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    proof = codebook_check()
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    allowed = dict(reg['sources'], **reg['archives'][phase])
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, medians, totals = [], {}, {}, {}, {}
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
            original, aged, previous = [read(f'results/{study}/{phase}/{view}.json.gz')
                                         for study in ('E1193', 'E1198', 'E1205')]
            lines, excluded = prepare(frame, previous, audit)
            assert excluded == original['excluded']
            result = evaluate(lines, original, aged, previous, index, audit, budget)
            result['excluded'] = excluded
            totals[view], medians[view], summaries[view] = result['totals'], result['medians'], result['gain']['summary']
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert tuple(totals[view][key] for key in ('lines', 'groups', 'tail_glyphs')) == expected
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = 'OPENING_HIDDEN_ADVANTAGE' if all(row['mean'] > .005 and row['low'] > 0
                                                   for row in summaries.values()) else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       medians=medians, totals=totals, codebook=proof, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
