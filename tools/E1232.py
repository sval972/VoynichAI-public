"""Compare the directional word model with a word-free glyph predictor."""

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1228 as opened

base, address = opened.base, opened.address
OUT = 'results/E1232'
METRICS = ('word_reverse', 'continuous_reverse', 'word_minus_continuous_asymmetry',
           'forward_word_minus_continuous', 'reverse_word_minus_continuous')


def triples(glyphs, size):
    padded = (size, size, *glyphs)
    return zip(padded, padded[1:], padded[2:])


def fit_sequences(sequences, size, audit):
    counts = np.zeros((size+1, size+1, size), dtype=np.int64)
    if audit:
        observations = Counter(cell for line in sequences for cell in triples(line, size))
        for cell, count in observations.items():
            counts[cell] = count
    else:
        for line in sequences:
            sequence = np.asarray([size, size, *line])
            np.add.at(counts, (sequence[:-2], sequence[1:-1], sequence[2:]), 1)
    assert not np.any(counts[:size, size])
    mass = counts + .5
    probabilities = mass / mass.sum(axis=2, keepdims=True)
    np.testing.assert_allclose(probabilities.sum(axis=2), 1., rtol=0, atol=1e-14)
    return np.log2(probabilities)


def score(glyphs, table, size, audit):
    if audit:
        return math.fsum(float(table[cell]) for cell in triples(glyphs, size))
    sequence = np.asarray([size, size, *glyphs])
    return float(table[sequence[:-2], sequence[1:-1], sequence[2:]].sum())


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
        assert len(glyphs) == old['glyphs']
        row['glyphs'] = [address.INDEX[glyph] for glyph in glyphs]
    rows, groups = [], []
    size = len(base.UNITS)
    for fold in range(5):
        training = [row for row in lines if row['fold'] != fold]
        assert sorted({row['group'] for row in training}) == archived['fits'][fold]['groups']
        forward = fit_sequences((row['glyphs'] for row in training), size, audit)
        reverse = fit_sequences((row['glyphs'][::-1] for row in training), size, audit)
        by_group = defaultdict(list)
        for row in lines:
            if row['fold'] == fold:
                glyphs = row['glyphs']
                prediction = [score(glyphs, forward, size, audit), score(glyphs[::-1], reverse, size, audit)]
                by_group[row['group']].append(dict(source_index=row['source_index'], group=row['group'],
                                                 fold=fold, glyphs=len(glyphs), continuous=prediction))
        for group, records in sorted(by_group.items()):
            old = old_groups[group]
            n = sum(row['glyphs'] for row in records)
            assert n == old['glyphs'] and len(records) == old['lines']
            continuous = [math.fsum(column) for column in zip(*(r['continuous'] for r in records), strict=True)]
            word = old['parts']['conditional']
            wr, cr = word[1]-word[0], continuous[1]-continuous[0]
            assert math.isclose(wr, old['gains']['conditional'], abs_tol=1e-10, rel_tol=0)
            gains = dict(zip(METRICS, (wr, cr, wr-cr, word[0]-continuous[0], word[1]-continuous[1]), strict=True))
            groups.append(dict(group=group, glyphs=n, lines=len(records), word=word, continuous=continuous, gains=gains))
            rows.extend(records)
            budget()
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {name: sampler([dict(glyphs=row['glyphs'], gain_bits=row['gains'][name]) for row in groups],
                               1232000 + index) for name in METRICS}
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == archived['totals']
    return dict(rows=rows, groups=groups, contrasts=contrasts, totals=totals, excluded=excluded)


def decision(summaries):
    primary = [row['word_minus_continuous_asymmetry'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in primary):
        return 'WORD_MODEL_ASYMMETRY'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in primary):
        return 'CONTINUOUS_ASYMMETRY'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in primary):
        return 'DIRECTIONAL_EQUIVALENCE'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1232_registration.json')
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
            archived = read(f'results/E1231/{phase}/{view}.json.gz')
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
