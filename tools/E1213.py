"""Compare distance from each word edge at the same interior targets."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1203 as matched
from tools.E1203 import archive, base

OUT = 'results/E1213'
CONTRASTS = {'grouped_minus_literal': 'start_minus_end', 'grouped_minus_pooled': 'start_minus_pooled',
             'literal_minus_pooled': 'end_minus_pooled'}
OUTCOMES = {'GROUPED_ADVANTAGE': 'START_ADVANTAGE', 'LITERAL_ADVANTAGE': 'END_ADVANTAGE',
            'UNRESOLVED': 'UNRESOLVED'}


def clocks(events, audit):
    if audit:
        reversed_clocks = []
        remaining = 0
        for cell, age, stop in reversed(events):
            remaining = 1 if stop else remaining + 1
            reversed_clocks.append((cell, age, remaining))
        return list(reversed(reversed_clocks))
    result, pending = [], []
    for cell, age, stop in events:
        pending.append((cell, age))
        assert age == len(pending)
        if stop:
            result.extend((cell, index, age + 1 - index) for cell, index in pending)
            pending.clear()
    assert not pending
    return result


def prepare(frame, view, audit):
    lines, excluded = base.project(frame, audit)
    groups = {line['group'] for line in lines}
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    assert (len(lines), len(groups), sum(len(line['events']) for line in lines)) == expected
    shifted_by_group = Counter({group: 0 for group in groups})
    matching_lengths = [Counter(), Counter()]
    records = []
    for line in lines:
        values = clocks(line['events'], audit)
        assert len(values) == len(line['events'])
        line['clocks'] = values
        differing = 0
        for _, start, end in values:
            if matched.eligible(start, end):
                length = start + end - 1
                matching_lengths[0][(start, length)] += 1
                matching_lengths[1][(end, length)] += 1
                differing += start != end
        shifted_by_group[line['group']] += differing
        identity = {key: value for key, value in line.items() if key not in ('events', 'clocks')}
        digest = hashlib.sha256(json.dumps(values, separators=(',', ':')).encode('ascii')).hexdigest()
        records.append(dict(identity, glyphs=len(values), shifted=differing, clocks_sha256=digest))
    assert matching_lengths[0] == matching_lengths[1]
    shifted = sum(shifted_by_group.values())
    supported_groups = sum(n >= 10 for n in shifted_by_group.values())
    return lines, dict(ready=shifted >= 600 and supported_groups >= 20, shifted=shifted,
                       groups_with_ten=supported_groups, shifted_by_group=dict(shifted_by_group),
                       matched_by_position_length=[[p, length, n] for (p, length), n in sorted(matching_lengths[0].items())],
                       records=records, excluded=excluded)


def named_result(lines, index, audit, budget):
    result = matched.evaluate(lines, index, audit, budget)
    result['contrasts'] = {CONTRASTS[name]: value for name, value in result['contrasts'].items()}
    for row in result['rows']:
        row['gains'] = {CONTRASTS[name]: value for name, value in row['gains'].items()}
    return result


def decide(summaries):
    mapped = {view: {old: values[new] for old, new in CONTRASTS.items()} for view, values in summaries.items()}
    return OUTCOMES[matched.decision(mapped)]


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1213_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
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
            old = base.readgz(f'{OUT}/producer/{name}.json.gz')
            if 'fits' in result:
                matched.compare(result, old)
            else:
                assert result == old
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            assert path not in consumed
            consumed.append(path)
            frame = json.loads(archive.read_once(path, base.SOURCES[path]))
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            prepared[view], readiness = prepare(frame, view, audit)
            gates[view] = {key: readiness[key] for key in ('ready', 'shifted', 'groups_with_ten')}
            output(f'{view}_readiness', dict(original=original, **readiness))
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                result = named_result(prepared[view], index, audit, budget)
                assert sum(row['shifted'] for row in result['rows']) == gates[view]['shifted']
                summaries[view] = {name: row['shifted']['summary'] for name, row in result['contrasts'].items()}
                all_tail[view] = {name: row['all_tail']['summary'] for name, row in result['contrasts'].items()}
                output(view, result)
            outcome = decide(summaries)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and gates == producer['gates']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       all_tail=all_tail, gates=gates, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key not in ('outputs', 'all_tail')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
