"""Compare the word-edge effect with preceding and following glyphs."""

from collections import defaultdict
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1213 as edge
from tools.E1207 import cut
from tools.E1213 import archive, base

OUT = 'results/E1219'
MEASURES = ('left_end_minus_start', 'left_end_minus_pooled', 'left_start_minus_pooled',
            'right_end_minus_start', 'right_end_minus_pooled', 'right_start_minus_pooled', 'interaction')


def reflected(words, audit):
    for word in words:
        if audit:
            for i in range(len(word) - 3, -1, -1):
                yield (word[i + 2], word[i + 1], word[i]), len(word) - i, i + 1
        else:
            reverse = word[::-1]
            for end, cell in enumerate(zip(reverse, reverse[1:], reverse[2:]), 3):
                yield cell, end, len(word) + 1 - end


def prepare(frame, view, saved, audit):
    lines, readiness = edge.prepare(frame, view, audit)
    assert all(saved[key] == value for key, value in readiness.items())
    for line in lines:
        words, _ = cut(line['events'], audit)
        assert len(words) == line['supplied_tail_words']
        clocks = list(reflected(words, audit))
        assert sum(edge.matched.eligible(a, b) for _, a, b in clocks) == sum(
            edge.matched.eligible(a, b) for _, a, b in line['clocks'])
        line['clocks'] = clocks
    return lines, readiness['excluded']


def line_scores(left, right):
    left_gains, right_gains = left['gains'], right['gains']
    left_effect = -left_gains['start_minus_end']
    right_effect = right_gains['grouped_minus_literal']
    return dict(left_end_minus_start=left_effect, left_end_minus_pooled=left_gains['end_minus_pooled'],
                left_start_minus_pooled=left_gains['start_minus_pooled'],
                right_end_minus_start=right_effect, right_end_minus_pooled=right_gains['grouped_minus_pooled'],
                right_start_minus_pooled=right_gains['literal_minus_pooled'], interaction=left_effect-right_effect)


def evaluate(lines, old, index, audit, budget):
    archived = {row['source_index']: row for row in old['rows']}
    assert len(archived) == len(lines)
    rows, fits, by_group = [], {}, defaultdict(list)
    for fold in range(5):
        fitting = [line for line in lines if line['fold'] != fold]
        query = [line for line in lines if line['fold'] == fold]
        groups = sorted({line['group'] for line in fitting})
        assert groups == old['fits'][str(fold)]['groups'] and not set(groups) & {line['group'] for line in query}
        model = edge.matched.fit(fitting, audit)
        fits[str(fold)] = dict(groups=groups, pooled=model[2].tolist(), counts_end_then_start=model[3].tolist())
        for line in query:
            left = archived[line['source_index']]
            right = edge.matched.score(line, model, audit)
            identity = ('source_index', 'group', 'locus', 'glyphs', 'shifted')
            assert all(left[key] == right[key] for key in identity)
            row = dict({key: right[key] for key in identity}, gains=line_scores(left, right))
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in MEASURES:
        groups = [dict(group=group, glyphs=sum(row['glyphs'] for row in records),
                       shifted=sum(row['shifted'] for row in records),
                       gain_bits=math.fsum(row['gains'][key] for row in records)) for group, records in sorted(by_group.items())]
        primary = [dict(group=row['group'], glyphs=row['shifted'], gain_bits=row['gain_bits'])
                   for row in groups if row['shifted']]
        contrasts[key] = dict(groups=groups, shifted=sampler(primary, 1219000 + index),
                              all_tail=sampler(groups, 1219000 + index))
    totals = dict(lines=len(rows), groups=len(by_group), glyphs=sum(row['glyphs'] for row in rows),
                  shifted=sum(row['shifted'] for row in rows))
    old_mean = old['contrasts']['start_minus_end']['shifted']['summary']['mean']
    assert abs(contrasts['left_end_minus_start']['shifted']['summary']['mean'] + old_mean) < 1e-12
    return dict(rows=rows, fits=fits, contrasts=contrasts, totals=totals)


def decide(summaries):
    def passes(name, direction=1):
        return all(direction * row[name]['mean'] > .005 and
                   (row[name]['low'] > 0 if direction == 1 else row[name]['high'] < 0) for row in summaries.values())

    left = passes('left_end_minus_start') and passes('left_end_minus_pooled')
    if left and passes('right_end_minus_start') and passes('right_end_minus_pooled'):
        return 'END_BOTH'
    if left and passes('right_end_minus_start', -1) and passes('right_start_minus_pooled'):
        return 'EDGE_REVERSAL'
    return 'CONTEXT_INTERACTION' if passes('interaction') else 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1219_registration.json')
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
    consumed, outputs, summaries, totals, all_tail = [], {}, {}, {}, {}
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
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            saved = read(f'results/E1213/{phase}/{view}_readiness.json.gz')
            assert saved['original'] == original and saved['ready']
            left = read(f'results/E1213/{phase}/{view}.json.gz')
            lines, excluded = prepare(frame, view, saved, audit)
            result = evaluate(lines, left, index, audit, budget)
            result['excluded'] = excluded
            totals[view] = result['totals']
            expected = {'ZL_EVA': (670, 42, 22792, 3108), 'IT_EVA': (1467, 44, 53168, 6808)}[view]
            assert tuple(totals[view][key] for key in ('lines', 'groups', 'glyphs', 'shifted')) == expected
            summaries[view] = {key: value['shifted']['summary'] for key, value in result['contrasts'].items()}
            all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                edge.matched.compare(result, base.readgz(f'{OUT}/producer/{view}.json.gz'))
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decide(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       all_tail=all_tail, totals=totals, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'all_tail')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
