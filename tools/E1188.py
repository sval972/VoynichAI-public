"""Test word-length carry against reset and a matched two-word lag."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1187 as calibration

OUT = 'results/E1188'
MODELS = ('GLOBAL', 'NEAR', 'FAR')
CONTRASTS = ((1, 0), (1, 2), (2, 0))


def targets(line, audit):
    events = line['events']
    tail_count = line['supplied_tail_words']
    if audit:
        ends = [0, *(i + 1 for i, event in enumerate(events) if event[2])]
        assert len(ends) == tail_count + 1 and ends[-1] == len(events)
        for slot in range(2, tail_count - 1):
            near = ends[slot] - ends[slot - 1]
            far = ends[slot - 1] - ends[slot - 2]
            for cell, age, stop in events[ends[slot]:ends[slot + 1]]:
                yield cell, age, stop, near > 4, far > 4
        return
    lengths = []
    for cell, age, stop in events:
        if 2 <= len(lengths) < tail_count - 1:
            yield cell, age, stop, lengths[-1] > 4, lengths[-2] > 4
        if stop:
            lengths.append(age)
    assert len(lengths) == tail_count


def fit_offsets(cells, audit):
    return [calibration.offset(cells[0], audit),
            [calibration.offset(bucket, audit) for bucket in cells[1:3]],
            [calibration.offset(bucket, audit) for bucket in cells[3:5]]]


def fit(lines, audit):
    shared = base.fit(lines, audit)
    counts = Counter((cell, min(age, base.AGE_BINS), stop, near, far)
                     for line in lines for cell, age, stop, near, far in line['targets'])
    cells = [[] for _ in range(5)]
    support = set()
    for cell, age in sorted({key[:2] for key in counts}):
        hazard = base.event_probabilities(shared, cell, age)[1][1]
        stops = [0] * 5
        visits = [0] * 5
        for stop in (False, True):
            for near in (False, True):
                for far in (False, True):
                    n = counts[cell, age, stop, near, far]
                    for index in (0, 1 + near, 3 + far):
                        visits[index] += n
                        stops[index] += n * stop
        for index, bucket in enumerate(cells):
            if visits[index]:
                bucket.append((hazard, stops[index], visits[index]))
        if min(visits[1:]) >= 5:
            support.add((cell, age))
    return shared, fit_offsets(cells, audit), support


def prepare(frame, audit, budget):
    lines, excluded = base.project(frame, audit)
    for line in lines:
        line['targets'] = list(targets(line, audit))
    fit_groups = {}
    models = {}
    for fold in range(5):
        fitting = [line for line in lines if line['fold'] != fold]
        groups = sorted({line['group'] for line in fitting})
        assert not set(groups) & {line['group'] for line in lines if line['fold'] == fold}
        fit_groups[str(fold)] = groups
        models[fold] = fit(fitting, audit)
        budget()
    by_group = Counter({line['group']: 0 for line in lines})
    for line in lines:
        support = models[line['fold']][2]
        by_group[line['group']] += sum((cell, min(age, base.AGE_BINS)) in support
                                      for cell, age, _, _, _ in line['targets'])
    events = sum(by_group.values())
    groups = sum(n >= 10 for n in by_group.values())
    readiness = dict(supported_events=events, groups_with_ten=groups, events_by_group=dict(by_group),
                     ready=events >= 600 and groups >= 20)
    return lines, excluded, models, fit_groups, readiness


def evaluate(lines, models, fit_groups, view_index, audit, budget):
    by_group = defaultdict(list)
    line_scores = []
    for line in lines:
        model, shifts, _ = models[line['fold']]
        glyph_terms = []
        stop_terms = [[], [], []]
        for cell, age, stop, near, far in line['targets']:
            assert 1 <= age < base.AGE_CAP
            glyph, hazards = base.event_probabilities(model, cell, age)
            glyph_terms.append(math.log(glyph))
            for terms, delta in zip(stop_terms, (shifts[0], shifts[1][near], shifts[2][far])):
                terms.append(calibration.stop_logp(hazards[1], delta, stop, audit))
        identity = {key: line[key] for key in ('source_index', 'locus', 'page', 'group', 'fold', 'supplied_tail_words')}
        encoded = json.dumps(line['targets'], separators=(',', ':')).encode('ascii')
        row = dict(identity, units=len(glyph_terms), glyph_logp=math.fsum(glyph_terms),
                   stop_logps=list(map(math.fsum, stop_terms)), sha256=hashlib.sha256(encoded).hexdigest())
        line_scores.append(row)
        if row['units']:
            by_group[row['group']].append(row)
        budget()
    comparisons = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for higher, lower in CONTRASTS:
        records = []
        for group, rows in sorted(by_group.items()):
            gains = [(row['stop_logps'][higher] - row['stop_logps'][lower]) / math.log(2) for row in rows]
            records.append(dict(group=group, gain_bits=math.fsum(gains), glyphs=sum(row['units'] for row in rows)))
        key = f'{MODELS[higher]}_minus_{MODELS[lower]}'
        comparisons[key] = dict(groups=records, bootstrap=sampler(records, 1188000 + view_index))
    fits = {str(fold): dict(groups=fit_groups[str(fold)], shifts=values[1], supported_cells=len(values[2]))
            for fold, values in models.items()}
    return dict(line_scores=line_scores, fits=fits, comparisons=comparisons)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1188_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert not path.startswith(('data/raw/', 'results/E1165/')) and base.sha(path) == digest
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    seen = []
    outputs = {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, value):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            base.near(value, base.readgz(f'{OUT}/producer/{name}.json.gz'), name)
        base.write(path, value, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prepared = {}
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            seen.append(path)
            payload = (ROOT / path).read_bytes()
            assert len(payload) <= 16 * 1024**2 and hashlib.sha256(payload).hexdigest() == base.SOURCES[path]
            raw = gzip.decompress(payload)
            assert len(raw) <= 64 * 1024**2
            decoded_bytes += len(raw)
            frame = json.loads(raw)
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            parts = prepared[view] = prepare(frame, audit, budget)
            lines, excluded, _, _, readiness = parts
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert (len(lines), len(readiness['events_by_group']), sum(len(line['events']) for line in lines)) == expected
            output(f'{view}_readiness', dict(original=original, excluded=excluded, readiness=readiness))
        summaries = {}
        decision = 'UNASSESSABLE_SUPPORT'
        if all(parts[-1]['ready'] for parts in prepared.values()):
            for index, view in enumerate(base.VIEWS):
                lines, _, models, fit_groups, _ = prepared[view]
                result = evaluate(lines, models, fit_groups, index, audit, budget)
                output(view, result)
                summaries[view] = {key: entry['bootstrap']['summary'] for key, entry in result['comparisons'].items()}
            primary = [summary for view in summaries.values() for key, summary in view.items() if key.startswith('NEAR_')]
            assert len(primary) == 4
            decision = 'PASS' if all(s['mean'] > .005 and s['low'] > 0 for s in primary) else 'MISSED'
        if audit:
            base.near(summaries, production['summaries'], 'summaries')
            assert decision == production['decision']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', decision=decision, summaries=summaries,
                       seconds=time.monotonic() - start, sources_consumed=seen, decoded_bytes=decoded_bytes,
                       output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=seen, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
