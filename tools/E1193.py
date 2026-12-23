"""Test whether space-containing addresses explain joint emission gains."""

from collections import defaultdict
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
from tools import E1182 as base, E1192 as address

OUT = 'results/E1193'
CLOSURE = 'data/metadata/E1192_exposure_and_closure.json'
CONTRASTS = ('full_minus_hybrid', 'hybrid_minus_separable')


def hybrid_table(visits, full, audit):
    hybrid = full.copy()
    hybrid[:-1, :-1] = address.probability_tables(visits[:-1, :-1] + .5, audit)[1]
    assert np.array_equal(hybrid[-1], full[-1]) and np.array_equal(hybrid[:, -1], full[:, -1])
    return hybrid


def position(cell, age):
    near_space = base.SPACE in cell[:2]
    assert near_space == (age <= 2)
    return int(near_space)


def line_score(line, tables, hazards):
    result = address.score(line, tables, hazards)
    diagnostic = [[], []]
    role_events = [0, 0]
    for cell, age, _ in line['events']:
        i = tuple(address.INDEX[glyph] for glyph in cell)
        role = position(cell, age)
        if role == 1:
            assert tables[(1, *i)] == tables[(2, *i)]
        diagnostic[role].append(math.log2(tables[(2, *i)]) - math.log2(tables[(0, *i)]))
        role_events[role] += 1
    contributions = list(map(math.fsum, diagnostic))
    assert abs(sum(contributions) - (result['glyph_logps'][2] - result['glyph_logps'][0]) / math.log(2)) < 1e-9
    return dict(result, original_full_gain_bits_by_role=contributions, events_by_role=role_events)


def evaluate(frame, view, index, audit, budget):
    lines, excluded = base.project(frame, audit)
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    assert (len(lines), len({row['group'] for row in lines}), sum(len(row['events']) for row in lines)) == expected
    rows, fits = [], {}
    by_group = defaultdict(list)
    for fold in range(5):
        fitting = [row for row in lines if row['fold'] != fold]
        query = [row for row in lines if row['fold'] == fold]
        fit_groups = sorted({row['group'] for row in fitting})
        assert not set(fit_groups) & {row['group'] for row in query}
        tables, hazards, visits, stops = address.fit(fitting, audit)
        models = np.stack((tables[1], hybrid_table(visits, tables[2], audit), tables[2]))
        fits[str(fold)] = dict(groups=fit_groups, visits=visits.tolist(), stops=stops.tolist(), tables=models.tolist())
        for line in query:
            row = line_score(line, models, hazards)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key, upper, lower in zip(CONTRASTS, (2, 1), (1, 0)):
        groups = []
        for group, recs in sorted(by_group.items()):
            difference = math.fsum(r['glyph_logps'][upper] - r['glyph_logps'][lower] for r in recs) / math.log(2)
            groups.append(dict(group=group, glyphs=sum(r['events'] for r in recs), gain_bits=difference))
        contrasts[key] = dict(groups=groups, bootstrap=sampler(groups, 1193000 + index))
    descriptive = [dict(events=sum(r['events_by_role'][role] for r in rows),
                        equal_group_bits_per_all_glyphs=math.fsum(
                            math.fsum(r['original_full_gain_bits_by_role'][role] for r in recs) /
                            sum(r['events'] for r in recs) for recs in by_group.values()) / len(by_group))
                   for role in (0, 1)]
    return dict(excluded=excluded, line_scores=rows, folds=fits, contrasts=contrasts, descriptive=descriptive)


def decision(summaries):
    if all(r[CONTRASTS[0]]['mean'] > .005 and r[CONTRASTS[0]]['low'] > 0 for r in summaries.values()):
        return 'INTERIOR_JOINT_ADVANTAGE'
    if all(r[CONTRASTS[1]]['mean'] > .005 and r[CONTRASTS[1]]['low'] > 0 and
           r[CONTRASTS[0]]['high'] < .005 for r in summaries.values()):
        return 'BOUNDARY_RULES_SUFFICIENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1193_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries, descriptive = [], {}, {}, {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        original_results = base.load(CLOSURE)['producer']['summaries']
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
            descriptive[view] = result['descriptive']
            summaries[view] = {key: entry['bootstrap']['summary'] for key, entry in result['contrasts'].items()}
            inherited = -original_results[view]['separable_minus_full']['mean']
            assert abs(math.fsum(d['equal_group_bits_per_all_glyphs'] for d in descriptive[view]) - inherited) < 1e-10
            assert abs(math.fsum(d['mean'] for d in summaries[view].values()) - inherited) < 1e-10
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                saved = base.readgz(f'{OUT}/producer/{view}.json.gz')
                address.compare_results(result, saved)
                base.near(result['descriptive'], saved['descriptive'], 'descriptive')
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries)
        if audit:
            base.near(summaries, production['summaries'], 'summaries')
            assert outcome == production['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       descriptive=descriptive, seconds=time.monotonic() - start, sources_consumed=consumed,
                       decoded_bytes=decoded_bytes, output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
