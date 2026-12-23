"""Exact relaxed minimum stock under two word-stopping rules."""

from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base

OUT = 'results/E1191'


def thresholds(events, audit):
    if audit:
        intervals = sorted(((1, age) if stop else (age + 1, base.AGE_CAP) for age, stop in events),
                           key=lambda interval: interval[1])
        selected = []
        for low, high in intervals:
            if not selected or selected[-1] < low:
                selected.append(high)
        return selected
    lowest_stop = min((age for age, stop in events if stop), default=None)
    highest_continue = max((age for age, stop in events if not stop), default=0)
    if lowest_stop is None:
        return [base.AGE_CAP]
    if highest_continue < lowest_stop:
        return [lowest_stop]
    return [lowest_stop, base.AGE_CAP]


def inventory(lines, audit, budget):
    cells = defaultdict(Counter)
    records = []
    for line in lines:
        events = line['events']
        for cell, age, stop in events:
            assert 1 <= age < base.AGE_CAP
            cells[cell][age, stop] += 1
        record = {key: value for key, value in line.items() if key != 'events'}
        serialized = json.dumps(events, separators=(',', ':')).encode('ascii')
        records.append(dict(record, events=len(events), event_sha256=hashlib.sha256(serialized).hexdigest()))
        budget()
    certificates = []
    for cell, counts in sorted(cells.items()):
        chosen = thresholds(counts, audit)
        marks = sorted({stop for _, stop in counts})
        assert all(any((age >= n) == stop for n in chosen) for age, stop in counts)
        assert len(chosen) <= len(marks)
        certificates.append(dict(cell=list(cell), counts=[[age, stop, n] for (age, stop), n in sorted(counts.items())],
                                 thresholds=chosen, fixed_marks=marks))
    fixed = sum(len(row['fixed_marks']) for row in certificates)
    threshold = sum(len(row['thresholds']) for row in certificates)
    summary = dict(cells=len(cells), fixed=fixed, threshold=threshold, saving=fixed - threshold,
                   mixed_cells=fixed - len(cells), events=sum(row['events'] for row in records),
                   lines=len(records), groups=len({line['group'] for line in lines}))
    assert summary['events'] == sum(sum(r[2] for r in row['counts']) for row in certificates)
    return dict(summary=summary, certificates=certificates, lines=records)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1191_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries = [], {}, {}
    decoded_bytes = output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            source = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(source)
            blob = (ROOT / source).read_bytes()
            assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == base.SOURCES[source]
            raw = gzip.decompress(blob)
            assert len(raw) <= 64 * 1024**2
            decoded_bytes += len(raw)
            frame = json.loads(raw)
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            lines, excluded = base.project(frame, audit)
            result = inventory(lines, audit, budget)
            result.update(excluded=excluded, original=original)
            summaries[view] = summary = result['summary']
            assert tuple(summary[k] for k in ('lines', 'groups', 'events')) == expected
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                assert result == base.readgz(f'{OUT}/producer/{view}.json.gz')
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = 'SAVING_IN_BOTH' if all(r['saving'] > 0 for r in summaries.values()) else 'NO_JOINT_SAVING'
        if audit:
            assert summaries == production['summaries'] and outcome == production['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       seconds=time.monotonic() - start, sources_consumed=consumed, decoded_bytes=decoded_bytes,
                       output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
