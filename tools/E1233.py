"""Attribute the directional score of the frozen continuous glyph model."""

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1232 as continuous

base, opened = continuous.base, continuous.opened
OUT = 'results/E1233'
METRICS = ('endpoint', 'internal', 'total')


def pair_normalizers(sequences, size, audit):
    a, c, starts, ends = (np.zeros((size, size), dtype=np.int64) for _ in range(4))
    if audit:
        triples = Counter((a0, b, c0) for line in sequences for a0, b, c0 in zip(line, line[1:], line[2:]))
        reversed_triples = Counter(cell for line in sequences
                                   for cell in continuous.triples(line[::-1], size) if size not in cell)
        assert triples == Counter({(a0, b, c0): n for (c0, b, a0), n in reversed_triples.items()})
        for (a0, b, c0), n in triples.items():
            a[a0, b] += n
            c[b, c0] += n
    else:
        for line in sequences:
            arr = np.asarray(line)
            np.add.at(a, (arr[:-2], arr[1:-1]), 1)
            np.add.at(c, (arr[1:-1], arr[2:]), 1)
    for line in sequences:
        starts[tuple(line[:2])] += 1
        ends[tuple(line[-2:])] += 1
    np.testing.assert_array_equal(a-c, starts-ends)
    return np.log2(a + .5*size), np.log2(c + .5*size)


def components(line, forward, reverse, a, c, size, audit):
    begin, end = tuple(line[:2]), tuple(line[-2:])
    first = continuous.score(end[::-1], reverse, size, audit) - continuous.score(begin, forward, size, audit)
    endpoint = float(first + a[begin] - c[end])
    if audit:
        internal = math.fsum(float(a[x, y]-c[x, y]) for x, y in zip(line[1:-2], line[2:-1], strict=True))
    else:
        arr = np.asarray(line)
        inner = arr[1:-2], arr[2:-1]
        internal = float(np.sum(a[inner]-c[inner]))
    return endpoint, internal


def evaluate(frame, archived, index, audit, budget):
    lines, excluded = base.project(frame, audit)
    assert excluded == archived['excluded']
    old_rows = {row['source_index']: row for row in archived['rows']}
    old_groups = {row['group']: row for row in archived['groups']}
    raw = {row['source_index']: row['line'] for row in frame}
    assert len(lines) == len(old_rows)
    for row in lines:
        key = row['source_index']
        old = old_rows[key]
        assert all(row[field] == old[field] for field in ('group', 'fold'))
        glyphs = opened.decode_stream(raw[key].replace(' ', ''), audit)
        assert len(glyphs) == old['glyphs'] and len(glyphs) >= 3
        row['glyphs'] = [continuous.address.INDEX[glyph] for glyph in glyphs]
    rows, groups = [], []
    size = len(base.UNITS)
    for fold in range(5):
        fitting = [row['glyphs'] for row in lines if row['fold'] != fold]
        a, c = pair_normalizers(fitting, size, audit)
        forward = continuous.fit_sequences(fitting, size, audit)
        reverse = continuous.fit_sequences([line[::-1] for line in fitting], size, audit)
        by_group = defaultdict(list)
        for row in lines:
            if row['fold'] != fold:
                continue
            key, glyphs = row['source_index'], row['glyphs']
            scores = (continuous.score(glyphs, forward, size, audit),
                      continuous.score(glyphs[::-1], reverse, size, audit))
            base.near(list(scores), old_rows[key]['continuous'], 'E1232 line scores')
            endpoint, internal = components(glyphs, forward, reverse, a, c, size, audit)
            total = scores[1] - scores[0]
            assert math.isclose(endpoint+internal, total, rel_tol=0, abs_tol=1e-10)
            by_group[row['group']].append(dict(source_index=key, group=row['group'], fold=fold,
                                              glyphs=len(glyphs), endpoint=endpoint, internal=internal, total=total))
        for group, records in sorted(by_group.items()):
            sums = {name: math.fsum(row[name] for row in records) for name in METRICS}
            old = old_groups[group]
            n = sum(row['glyphs'] for row in records)
            assert n == old['glyphs'] and len(records) == old['lines']
            assert math.isclose(sums['total'], old['gains']['continuous_reverse'], rel_tol=0, abs_tol=1e-9)
            groups.append(dict(group=group, glyphs=n, lines=len(records), gains=sums))
            rows.extend(records)
            budget()
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['glyphs'], gain_bits=row['gains'][name]) for row in groups],
                               1233000 + index) for name in METRICS}
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == archived['totals']
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals, excluded=excluded)


def decision(summaries):
    primary = [row['internal'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in primary):
        return 'POSITIVE_INTERNAL_COMPONENT'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in primary):
        return 'NEGATIVE_INTERNAL_COMPONENT'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in primary):
        return 'ENDPOINT_ACCOUNTING'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1233_registration.json')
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
        assert time.monotonic() - start < 300 and output_bytes < 64 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            archived = read(f'results/E1232/{phase}/{view}.json.gz')
            result = evaluate(frame, archived, index, audit, budget)
            totals[view] = result['totals']
            summaries[view] = {name: item['summary'] for name, item in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
