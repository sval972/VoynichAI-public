"""Compare age gains in matched directions on fully unspaced lines."""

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
from tools import E1198 as position, E1228 as opened

base, address = opened.base, opened.address
OUT = 'results/E1230'
METRICS = ('forward_age', 'reverse_age', 'forward_minus_reverse_age',
           'forward_minus_reverse_pooled', 'forward_minus_reverse_position')


def mirror_line(line, annotated_text, audit):
    if audit:
        words = [base.segment(word, True) for word in annotated_text.split(' ')]
    else:
        ends = [0, line['actual_first']]
        ends.extend(line['actual_first'] + i for i, (_, _, stop) in enumerate(line['events'], 1) if stop)
        words = [[address.STATES[glyph] for glyph in line['glyphs'][start:end]]
                 for start, end in zip(ends, ends[1:])]
    assert len(words) == line['supplied_tail_words'] + 1
    assert [address.INDEX[glyph] for word in words for glyph in word] == line['glyphs']
    reverse = [word[::-1] for word in reversed(words)]
    return dict(line, glyphs=line['glyphs'][::-1], actual_first=len(reverse[0]),
                events=list(base.events(reverse, audit)))


def fit_reverse(lines, audit):
    full, pooled_interior, hazard, ages, _ = position.fit(lines, audit)
    hybrid = full.copy()
    hybrid[:-1, :-1] = pooled_interior
    assert not np.any(full[-1, -1])
    np.testing.assert_allclose(full.sum(axis=2)[:-1], 1., rtol=0, atol=1e-14)
    np.testing.assert_allclose(full[-1, :-1].sum(axis=1), 1., rtol=0, atol=1e-14)
    return hybrid, full, {age: tables[0] for age, tables in ages.items()}, hazard


def evaluate(frame, counts, forward, index, audit, budget):
    lines, excluded = opened.prepare(frame, counts, audit)
    assert excluded == forward['excluded']
    raw = {row['source_index']: row['line'] for row in frame}
    old_rows = {row['source_index']: row for row in forward['rows']}
    old_groups = {row['group']: row for row in forward['groups']}
    count_groups = {row['group']: row for row in counts['groups']}
    mu = {row['fold']: Fraction(row['mu']) for row in counts['count_fits']}
    assert len(lines) == len(old_rows) and old_groups.keys() == count_groups.keys()
    mirrored = []
    for line in lines:
        key = line['source_index']
        old = old_rows[key]
        assert all(old[field] == line[field] for field in ('group', 'locus', 'event_sha256', 'actual_first'))
        assert old['glyphs'] == len(line['glyphs']) and old['tail_glyphs'] == len(line['events'])
        mirrored.append(mirror_line(line, raw[key], audit))
    rows, groups, fit_records = [], [], []
    for fold in range(5):
        training = [row for row in mirrored if row['fold'] != fold]
        query = [row for row in mirrored if row['fold'] == fold]
        train_groups = sorted({row['group'] for row in training})
        assert set(train_groups) == {g for g, row in count_groups.items() if row['fold'] != fold}
        assert mu[fold] == Fraction(sum(row['supplied_tail_words']-2 for row in training), len(training))
        model = fit_reverse(training, audit)
        fit_records.append(dict(fold=fold, groups=train_groups, lines=len(training),
                                events=sum(len(row['events']) for row in training), mu=str(mu[fold])))
        by_group = defaultdict(list)
        for line in query:
            full, restricted, opening = opened.line_spectra(line['glyphs'], model, line['actual_first'], audit)
            identity = {key: line[key] for key in ('source_index', 'locus', 'group', 'event_sha256')}
            event_bytes = json.dumps(line['events'], separators=(',', ':')).encode('ascii')
            identity.update(reverse_event_sha256=hashlib.sha256(event_bytes).hexdigest(),
                            glyphs=len(line['glyphs']), reverse_first=line['actual_first'])
            by_group[line['group']].append(dict(identity=identity, full=full, restricted=restricted, opening=opening))
            budget()
        for group, records in sorted(by_group.items()):
            scored, reverse = opened.leaf_scores(group, records, mu[fold], audit)
            old = old_groups[group]
            assert old['lines'] == reverse['lines'] and old['glyphs'] == reverse['glyphs']
            a, b = old['log_evidence'], reverse['log_evidence']
            forward_age = a['age_sep'] - a['pooled_full']
            reverse_age = b['age_sep'] - b['pooled_full']
            assert math.isclose(forward_age, old['gain_bits'], abs_tol=2e-9, rel_tol=0)
            assert math.isclose(reverse_age, reverse['gain_bits'], abs_tol=2e-9, rel_tol=0)
            gains = dict(zip(METRICS, (forward_age, reverse_age, forward_age-reverse_age,
                                      a['pooled_full']-b['pooled_full'], a['age_sep']-b['age_sep']), strict=True))
            groups.append(dict(group=group, lines=reverse['lines'], glyphs=reverse['glyphs'],
                               forward_log_evidence=a, reverse_log_evidence=b, gains=gains))
            rows.extend(scored)
            budget()
    groups.sort(key=lambda row: row['group'])
    assert {row['group'] for row in groups} == old_groups.keys() and len(rows) == len(old_rows)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    forward_groups = [old_groups[row['group']] for row in groups]
    base.near(sampler(forward_groups, 1228000 + index), forward['gain'], 'E1228 forward resampling')
    contrasts = {}
    for metric in METRICS:
        terms = [dict(glyphs=row['glyphs'], gain_bits=row['gains'][metric]) for row in groups]
        contrasts[metric] = sampler(terms, 1230000 + index)
    totals = dict(lines=len(rows), groups=len(groups), glyphs=sum(row['glyphs'] for row in rows))
    assert totals == {field: forward['totals'][field] for field in totals}
    return dict(rows=rows, groups=groups, fits=fit_records, contrasts=contrasts, totals=totals, excluded=excluded)


def decision(summaries):
    primary = [row['forward_minus_reverse_age'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in primary):
        return 'FORWARD_AGE_GAIN'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in primary):
        return 'REVERSE_AGE_GAIN'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in primary):
        return 'AGE_GAIN_EQUIVALENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1230_registration.json')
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
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            counts, forward = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1205', 'E1228')]
            result = evaluate(frame, counts, forward, index, audit, budget)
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
