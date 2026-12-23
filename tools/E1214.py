"""Charge word length and compare fixed edge factors with conditional AGE_SEP."""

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
from tools import E1210 as latent, E1213 as edge
from tools.E1210 import address, archive, base, common, spaces

OUT = 'results/E1214'
CONTRASTS = ('end_minus_base', 'start_minus_base', 'end_minus_start')
LENGTHS = tuple(range(6, 13))


def length_factors(length, model, audit):
    """Return the length mass and causal glyph factors conditional on length."""
    _, full, ages, hazard = model
    n = full.shape[-1]
    conditional = []
    assert 1 <= length <= base.AGE_CAP
    for age in range(length, 0, -1):
        emission = full
        if age in ages:
            emission = full.copy()
            emission[:n, :n] = ages[age]
        if age == length:
            weighted = emission * (1 if age == base.AGE_CAP else hazard)
            mass = weighted.sum(axis=2)
        else:
            event = emission * (1 - hazard)
            future = mass[:, :n]
            weighted = event * future[None, :, :]
            mass = np.einsum('abc,bc->ab', event, future) if audit else weighted.sum(axis=2)
        assert np.all(mass > 0)
        conditional.append(weighted / mass[:, :, None])
    return mass, list(reversed(conditional))


def clock_tables(fit, audit):
    pooled = np.asarray(fit['pooled'])
    counts = np.asarray(fit['counts'])
    assert np.array_equal(counts[0].sum(axis=0), counts[1].sum(axis=0))
    prior = address.probability_tables(pooled + .5, audit)[1]
    return np.asarray([[edge.matched.position.fit_position(cube, prior, audit)[0] for cube in side]
                       for side in counts])


def score_word(events, base_terms, factors, tables, audit):
    length = len(events)
    length_mass, conditional = factors
    assert length == len(conditional) == len(base_terms)
    initial = tuple(address.INDEX[glyph] for glyph in events[0][0][:2])
    reconstruction = [math.log2(length_mass[initial])]
    start_gain, end_gain = [], []
    for cell, start, _ in events:
        end = length + 1 - start
        idx = tuple(address.INDEX[glyph] for glyph in cell)
        q = conditional[start - 1][idx]
        reconstruction.append(math.log2(q))
        if start != end and edge.matched.eligible(start, end):
            for model, position, gains in ((0, start, start_gain), (1, end, end_gain)):
                replacement = tables[(model, position - 3, *idx)]
                gains.append(math.log2(replacement) - math.log2(q) if audit else math.log2(replacement / q))
    assert abs(math.fsum(reconstruction) - math.fsum(base_terms)) < 2e-9
    return math.fsum(start_gain), math.fsum(end_gain), len(start_gain)


def evaluate(frame, original, aged, clocks, index, audit, budget):
    lines, excluded = base.project(frame, audit)
    archived = {row['source_index']: row for row in aged['rows']}
    clock_rows = {row['source_index']: row for row in clocks['rows']}
    assert len(lines) == len(archived) == len(clock_rows)
    rows, by_group = [], defaultdict(list)
    for fold in range(5):
        query = [line for line in lines if line['fold'] == fold]
        fit = original['folds'][str(fold)]
        clock_fit = clocks['fits'][str(fold)]
        assert set(fit['groups']) == set(clock_fit['groups'])
        assert not set(fit['groups']) & {line['group'] for line in query}
        model = spaces.frozen_models(fit, aged['fits'][str(fold)], audit)
        tables = clock_tables(clock_fit, audit)
        lengths = {length: length_factors(length, model, audit) for length in LENGTHS}
        for line in query:
            old, clock = (ledger[line['source_index']] for ledger in (archived, clock_rows))
            assert all(old[key] == clock[key] == line[key] for key in ('locus', 'group'))
            events = line['events']
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert old['event_sha256'] == digest and len(events) == clock['glyphs']
            initial = address.INDEX[events[0][0][0]]
            glyphs = [address.INDEX[cell[2]] for cell, _, _ in events]
            cont, stop = spaces.weights(glyphs, initial, *model)
            terms = [math.log2((stop if ends else cont)[i, 2, age - 1])
                     for i, (_, age, ends) in enumerate(events)]
            baseline = math.fsum(terms)
            assert abs(baseline - old['glyph_bits'][2] - old['stop_bits']) < 2e-8
            _, ends = common.cut(events, audit)
            changed = [score_word(events[a:b], terms[a:b], lengths[b - a], tables, audit)
                       for a, b in zip(ends, ends[1:]) if b - a in lengths]
            start_gain = math.fsum(row[0] for row in changed)
            end_gain = math.fsum(row[1] for row in changed)
            shifted = sum(row[2] for row in changed)
            clock_difference = end_gain - start_gain
            assert shifted == clock['shifted'] and abs(clock_difference + clock['gains']['start_minus_end']) < 2e-8
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'],
                       glyphs=len(events), words=len(ends) - 1, event_sha256=digest, shifted=shifted,
                       base_bits=baseline, gains=dict(end_minus_base=end_gain, start_minus_base=start_gain,
                                                     end_minus_start=clock_difference))
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in CONTRASTS:
        groups = [dict(group=group, glyphs=sum(row['glyphs'] for row in records),
                       gain_bits=math.fsum(row['gains'][key] for row in records))
                  for group, records in sorted(by_group.items())]
        contrasts[key] = dict(groups=groups, draws=sampler(groups, 1214000 + index))
    totals = dict(lines=len(rows), groups=len(by_group), glyphs=sum(row['glyphs'] for row in rows),
                  shifted=sum(row['shifted'] for row in rows))
    return dict(rows=rows, contrasts=contrasts, excluded=excluded, totals=totals)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1214_registration.json')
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
            original, aged, clocks = [read(f'results/{study}/{phase}/{view}.json.gz')
                                     for study in ('E1193', 'E1198', 'E1213')]
            result = evaluate(frame, original, aged, clocks, index, audit, budget)
            totals[view] = result['totals']
            expected = {'ZL_EVA': (670, 42, 22792, 3108), 'IT_EVA': (1467, 44, 53168, 6808)}[view]
            assert tuple(totals[view][key] for key in ('lines', 'groups', 'glyphs', 'shifted')) == expected
            summaries[view] = {key: value['draws']['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        required = [view['end_minus_base'] for view in summaries.values()]
        outcome = 'END_OVER_LENGTH_CONDITIONAL_BASE' if all(r['mean'] > .005 and r['low'] > 0 for r in required) else 'MISSED'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, totals=totals,
                       seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
