"""Compare grouped-glyph and literal-codepoint position at identical targets."""

from collections import Counter, defaultdict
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

OUT = 'results/E1203'
AGES = position.AGES
CONTRASTS = {'grouped_minus_literal': (1, 2), 'grouped_minus_pooled': (1, 0), 'literal_minus_pooled': (2, 0)}


def clocks(events, audit):
    if audit:
        for i, (cell, age, _) in enumerate(events):
            prefix = events[i - age + 1:i]
            assert len(prefix) == age - 1
            yield cell, age, 1 + sum(len(row[0][2]) for row in prefix)
        return
    literal = 1
    for cell, age, stop in events:
        yield cell, age, literal
        literal = 1 if stop else literal + len(cell[2])


def eligible(grouped, literal):
    return grouped in AGES and literal in AGES


def cubes(fitting, audit):
    size = len(base.UNITS)
    pooled = np.zeros((size,) * 3, dtype=int)
    counts = np.zeros((2, len(AGES), size, size, size), dtype=int)
    events = (row for line in fitting for row in line['clocks'] if row[1] >= 3)
    frequencies = Counter(events) if audit else None
    weighted = frequencies.items() if audit else ((row, 1) for row in events)
    for (cell, g, c), n in weighted:
        idx = tuple(address.INDEX[glyph] for glyph in cell)
        pooled[idx] += n
        if eligible(g, c):
            counts[(0, g - 3, *idx)] += n
            counts[(1, c - 3, *idx)] += n
    assert np.array_equal(counts[0].sum(axis=0), counts[1].sum(axis=0))
    return pooled, counts


def fit(fitting, audit):
    pooled, counts = cubes(fitting, audit)
    prior = address.probability_tables(pooled + .5, audit)[1]
    tables = np.array([[position.fit_position(cube, prior, audit)[0] for cube in by_age] for by_age in counts])
    return prior, tables, pooled, counts


def prepare(frame, view, audit):
    lines, excluded = base.project(frame, audit)
    groups = {line['group'] for line in lines}
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    assert (len(lines), len(groups), sum(len(line['events']) for line in lines)) == expected
    matched = Counter({g: 0 for g in groups})
    records = []
    for line in lines:
        line['clocks'] = list(clocks(line['events'], audit))
        assert all(1 <= a <= c for _, a, c in line['clocks'])
        shifted = sum(eligible(a, c) and a != c for _, a, c in line['clocks'])
        matched[line['group']] += shifted
        identity = {k: v for k, v in line.items() if k not in ('events', 'clocks')}
        hashed = hashlib.sha256(json.dumps(line['clocks'], separators=(',', ':')).encode('ascii')).hexdigest()
        records.append(dict(identity, glyphs=len(line['events']), shifted=shifted, clocks_sha256=hashed))
    total = sum(matched.values())
    adequate = sum(v >= 10 for v in matched.values())
    return lines, dict(ready=total >= 600 and adequate >= 20, shifted=total, groups_with_ten=adequate,
                      shifted_by_group=dict(matched), records=records, excluded=excluded)


def score(line, model, audit):
    prior, tables, _, _ = model
    gains = {key: [] for key in CONTRASTS}
    pairs = Counter()
    for cell, g, c in line['clocks']:
        if not eligible(g, c) or g == c:
            continue
        idx = tuple(address.INDEX[unit] for unit in cell)
        probabilities = (prior[idx], tables[(0, g - 3, *idx)], tables[(1, c - 3, *idx)])
        for name, (hi, lo) in CONTRASTS.items():
            p, q = probabilities[hi], probabilities[lo]
            gains[name].append(math.log2(p) - math.log2(q) if audit else math.log2(p / q))
        pairs[g, c] += 1
    return dict(source_index=line['source_index'], group=line['group'], locus=line['locus'], glyphs=len(line['events']),
                shifted=sum(pairs.values()), age_pairs=[[g, c, n] for (g, c), n in sorted(pairs.items())],
                gains={key: math.fsum(values) for key, values in gains.items()})


def evaluate(lines, index, audit, budget):
    rows, fits, groups = [], {}, defaultdict(list)
    for fold in range(5):
        fitting = [line for line in lines if line['fold'] != fold]
        query = [line for line in lines if line['fold'] == fold]
        fit_groups = sorted({r['group'] for r in fitting})
        assert not set(fit_groups) & {r['group'] for r in query}
        model = fit(fitting, audit)
        fits[str(fold)] = dict(groups=fit_groups, pooled=model[2].tolist(), counts=model[3].tolist())
        for line in query:
            row = score(line, model, audit)
            rows.append(row)
            groups[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrast = {}
    for name in CONTRASTS:
        effect = [dict(group=g, glyphs=sum(r['glyphs'] for r in rs), shifted=sum(r['shifted'] for r in rs),
                       gain_bits=math.fsum(r['gains'][name] for r in rs)) for g, rs in sorted(groups.items())]
        primary = [dict(group=r['group'], glyphs=r['shifted'], gain_bits=r['gain_bits']) for r in effect if r['shifted']]
        contrast[name] = dict(groups=effect, shifted=sampler(primary, 1203000 + index),
                              all_tail=sampler(effect, 1203000 + index))
    return dict(rows=rows, fits=fits, contrasts=contrast)


def decision(summaries):
    def positive(record):
        return record['mean'] > .005 and record['low'] > 0

    if all(positive(v['grouped_minus_literal']) and positive(v['grouped_minus_pooled']) for v in summaries.values()):
        return 'GROUPED_ADVANTAGE'
    if all(v['grouped_minus_literal']['mean'] < -.005 and v['grouped_minus_literal']['high'] < 0 and
           positive(v['literal_minus_pooled']) for v in summaries.values()):
        return 'LITERAL_ADVANTAGE'
    return 'UNRESOLVED'


def compare(new, old):
    assert new['fits'] == old['fits']
    base.near(new['rows'], old['rows'], 'rows')
    for name, record in new['contrasts'].items():
        previous = old['contrasts'][name]
        for kind in ('shifted', 'all_tail'):
            base.near(record[kind], previous[kind], 'bootstrap')
        for a, b in zip(record['groups'], previous['groups'], strict=True):
            assert all(a[k] == b[k] for k in ('group', 'glyphs', 'shifted'))
            assert abs(a['gain_bits'] - b['gain_bits']) < 2e-8


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1203_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        for path, digest in old['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, gates, summaries, all_tail = [], {}, {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, result):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            prior = base.readgz(f'{OUT}/producer/{name}.json.gz')
            if 'fits' in result:
                compare(result, prior)
            else:
                assert result == prior
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            source = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(source)
            frame = json.loads(archive.read_once(source, base.SOURCES[source]))
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            lines, readiness = prepare(frame, view, audit)
            prepared[view] = lines
            gates[view] = {key: readiness[key] for key in ('ready', 'shifted', 'groups_with_ten')}
            output(f'{view}_readiness', dict(original=original, **readiness))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for i, view in enumerate(base.VIEWS):
                result = evaluate(prepared[view], i, audit, budget)
                assert sum(r['shifted'] for r in result['rows']) == gates[view]['shifted']
                output(view, result)
                summaries[view] = {name: r['shifted']['summary'] for name, r in result['contrasts'].items()}
                all_tail[view] = {name: r['all_tail']['summary'] for name, r in result['contrasts'].items()}
            outcome = decision(summaries)
        if audit:
            base.near(summaries, old['summaries'], 'summaries')
            assert outcome == old['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries, all_tail=all_tail,
                       gates=gates, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'all_tail')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
