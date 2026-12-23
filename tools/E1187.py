"""Conditional terminal-word stopping comparison on the registered TRAIN frames."""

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
from tools import E1182 as base

OUT = 'results/E1187'


def roles(line, audit=False):
    if audit:
        stops = 0
        reverse = []
        for cell, age, stop in reversed(line['events']):
            stops += stop
            reverse.append((cell, age, stop, stops == 1))
        assert stops == line['supplied_tail_words']
        return reversed(reverse)
    remaining = line['supplied_tail_words']
    result = []
    for cell, age, stop in line['events']:
        assert remaining > 0
        result.append((cell, age, stop, remaining == 1))
        remaining -= stop
    assert remaining == 0
    return result


def adjust(hazard, delta):
    scaled = hazard * math.exp(delta)
    return scaled / (1 - hazard + scaled)


def offset(cells, audit):
    def gradient(delta):
        if audit:
            observed = sum(stops for _, stops, _ in cells)
            expected = math.fsum(count / (1 + math.exp(math.log1p(-p) - math.log(p) - delta))
                                 for p, _, count in cells)
            return observed - expected - delta / 2
        return math.fsum(stops - count * adjust(p, delta) for p, stops, count in cells) - delta / 2

    lo, hi = -32., 32.
    assert gradient(lo) > 0 > gradient(hi)
    if audit:
        left, right = 0, 1 << 60
        while right - left > 1:
            middle = (left + right) // 2
            if gradient(math.ldexp(middle, -54) - 32) > 0:
                left = middle
            else:
                right = middle
        return math.ldexp(left + right, -55) - 32
    for _ in range(60):
        middle = lo + (hi - lo) / 2
        if gradient(middle) > 0:
            lo = middle
        else:
            hi = middle
    return (lo + hi) / 2


def prepare(frame, audit, budget):
    lines, excluded = base.project(frame, audit)
    for line in lines:
        line['roles'] = list(roles(line, audit))
    models = {}
    for fold in range(5):
        fitting = [line for line in lines if line['fold'] != fold]
        groups = sorted({line['group'] for line in fitting})
        assert not set(groups) & {line['group'] for line in lines if line['fold'] == fold}
        model = base.fit(fitting, audit)
        counts = Counter((cell, min(age, base.AGE_BINS), last, stop)
                         for line in fitting for cell, age, stop, last in line['roles'])
        cells = [[], []]
        cell_ages = sorted({(cell, age) for cell, age, _, _ in counts})
        for cell, age in cell_ages:
            p = base.event_probabilities(model, cell, age)[1][1]
            for last in (False, True):
                stops = counts[cell, age, last, True]
                cells[last].append((p, stops, stops + counts[cell, age, last, False]))
        shifts = [offset(cells[0] + cells[1], audit), *(offset(role, audit) for role in cells)]
        support = {(cell, age) for cell, age in cell_ages
                   if all(counts[cell, age, last, False] + counts[cell, age, last, True] >= 5
                          for last in (False, True))}
        models[fold] = (model, shifts, groups, support)
        budget()
    support_by_group = Counter({line['group']: 0 for line in lines})
    for line in lines:
        support_by_group[line['group']] += sum(last and (cell, min(age, base.AGE_BINS)) in models[line['fold']][3]
                                              for cell, age, _, last in line['roles'])
    supported = sum(support_by_group.values())
    groups = sum(count >= 10 for count in support_by_group.values())
    return lines, excluded, models, dict(events_by_group=dict(support_by_group), supported_events=supported,
                                         groups_with_ten=groups, ready=supported >= 600 and groups >= 20)


def stop_logp(hazard, delta, stop, audit):
    if audit:
        log_odds = math.log(hazard) - math.log1p(-hazard) + delta
        return -math.log1p(math.exp(-log_odds if stop else log_odds))
    probability = adjust(hazard, delta)
    return math.log(probability) if stop else math.log1p(-probability)


def evaluate(lines, models, view_index, audit, budget):
    records = []
    by_group = defaultdict(list)
    for line in lines:
        model, shifts, _, _ = models[line['fold']]
        glyph, global_stop, role_stop = [], [], []
        for cell, age, stop, last in line['roles']:
            assert 1 <= age < base.AGE_CAP
            emission, hazards = base.event_probabilities(model, cell, age)
            glyph.append(math.log(emission))
            global_stop.append(stop_logp(hazards[1], shifts[0], stop, audit))
            role_stop.append(stop_logp(hazards[1], shifts[1 + last], stop, audit))
        record = {key: value for key, value in line.items() if key not in ('events', 'roles')}
        encoded = json.dumps(line['roles'], separators=(',', ':')).encode('ascii')
        record.update(units=len(glyph), glyph_logp=math.fsum(glyph), global_stop=math.fsum(global_stop),
                      role_stop=math.fsum(role_stop), event_sha256=hashlib.sha256(encoded).hexdigest())
        records.append(record)
        by_group[line['group']].append(record)
        budget()
    groups = [dict(group=group, glyphs=sum(row['units'] for row in rows),
                   gain_bits=math.fsum((row['role_stop'] - row['global_stop']) / math.log(2) for row in rows))
              for group, rows in sorted(by_group.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    fits = {str(fold): dict(shifts=parts[1], groups=parts[2], supported_cells=len(parts[3]))
            for fold, parts in models.items()}
    return dict(fits=fits, line_scores=records, groups=groups, bootstrap=sampler(groups, 1187000 + view_index))


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1187_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert not path.startswith(('data/raw/', 'results/E1165/')) and base.sha(path) == digest
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, phase=phase, one_pass_each=True))
    start = time.monotonic()
    consumed = []
    outputs = {}
    output_bytes = decoded_bytes = 0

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
            consumed.append(path)
            payload = (ROOT / path).read_bytes()
            assert len(payload) <= 16 * 1024**2 and hashlib.sha256(payload).hexdigest() == base.SOURCES[path]
            decoded = gzip.decompress(payload)
            assert len(decoded) <= 64 * 1024**2
            decoded_bytes += len(decoded)
            frame = json.loads(decoded)
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            prepared[view] = prepare(frame, audit, budget)
            lines, excluded, _, support = prepared[view]
            expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
            assert (len(lines), len(support['events_by_group']), sum(len(r['events']) for r in lines)) == expected
            output(f'{view}_readiness', dict(original=original, admitted_lines=len(lines), excluded=excluded, support=support))
        ready = all(parts[-1]['ready'] for parts in prepared.values())
        summaries = {}
        if ready:
            for index, view in enumerate(base.VIEWS):
                lines, _, models, _ = prepared[view]
                result = evaluate(lines, models, index, audit, budget)
                output(view, result)
                summaries[view] = result['bootstrap']['summary']
        decision = 'UNASSESSABLE_SUPPORT'
        if ready:
            decision = 'PASS' if all(r['mean'] > .005 and r['low'] > 0 for r in summaries.values()) else 'MISSED'
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', seconds=time.monotonic() - start,
                       sources_consumed=consumed, decoded_bytes=decoded_bytes, outputs=outputs,
                       output_bytes=output_bytes, decision=decision, summaries=summaries)
        if audit:
            base.near(decision, producer['decision'], 'decision')
            base.near(summaries, producer['summaries'], 'summaries')
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({key: value for key, value in receipt.items() if key != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
