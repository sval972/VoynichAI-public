"""Compare a distant first glyph with one more contiguous glyph."""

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
from tools.E1210 import address, archive, base, common, spaces
from tools.E1222 import fit_offset

OUT = 'results/E1223'
LENGTHS = tuple(range(6, 13))
FIELDS = ('first', 'third_back')
MEASURES = ('first_minus_base', 'third_back_minus_base', 'first_minus_third_back')
N = len(base.UNITS)


def project_word(word):
    if len(word) not in LENGTHS:
        return None
    first, third, left, right, target = (address.INDEX[word[i]] for i in (0, -4, -3, -2, -1))
    return len(word), left, right, target, first, third


def final_masses(model, events):
    _, full, ages, hazard = model
    values = []
    for length, left, right, _, _, _ in events:
        weights = ages.get(length, full)[left, right] * hazard[left, right]
        assert np.all(weights > 0)
        values.append(np.log(weights / weights.sum()))
    return np.asarray(values)


def level_weights(mass, labels, categories, levels, audit):
    result = np.zeros((levels, mass.shape[1]))
    for key in np.unique(categories):
        keep = categories == key
        result[key] = fit_offset(mass[keep], labels[keep], audit)
    return result


def fit(model, events, audit):
    events = np.asarray(events)
    mass = final_masses(model, events)
    labels = events[:, 3]
    length = level_weights(mass, labels, events[:, 0], max(LENGTHS) + 1, audit)
    conditioned = mass + length[events[:, 0]]
    extras = [level_weights(conditioned, labels, events[:, axis], N, audit) for axis in (4, 5)]
    seen = [set(events[:, axis].tolist()) for axis in (4, 5)]
    return length, extras, seen


def scores(mass, event, fitted, audit):
    length, extras, seen = fitted
    age, _, _, target, first, third = event
    common = mass + length[age]
    logits = np.stack((common, common + extras[0][first], common + extras[1][third]))
    if audit:
        result = []
        for row in logits:
            pivot = max(row)
            result.append((row[target] - pivot - math.log(math.fsum(math.exp(v-pivot) for v in row))) / math.log(2))
    else:
        pivot = logits.max(axis=1)
        result = (logits[:, target] - pivot - np.log(np.exp(logits-pivot[:, None]).sum(axis=1))) / math.log(2)
    baseline, distal, local = result
    return (distal-baseline, local-baseline, distal-local), (first not in seen[0], third not in seen[1])


def prepare(frame, old, view, audit):
    lines, excluded = base.project(frame, audit)
    baseline = {row['source_index']: row for row in old['rows']}
    counts = Counter({line['group']: 0 for line in lines})
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    assert (len(lines), len(counts), sum(len(line['events']) for line in lines)) == expected
    assert len(baseline) == len(lines)
    for line in lines:
        prior = baseline[line['source_index']]
        assert all(prior[key] == line[key] for key in ('locus', 'group', 'page', 'fold'))
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert prior['event_sha256'] == digest and prior['events'] == len(events)
        words, _ = common.cut(events, audit)
        assert len(words) == line['supplied_tail_words']
        targets = [record for word in words if (record := project_word(word)) is not None]
        line.update(targets=targets, event_sha256=digest)
        counts[line['group']] += len(targets)
    total, spread = sum(counts.values()), sum(count >= 10 for count in counts.values())
    return lines, dict(total=total, groups_with_ten=spread, per_group=dict(counts), excluded=excluded,
                       ready=total >= 600 and spread >= 20)


def evaluate(lines, original, aged, index, audit, budget):
    rows, fits, by_group = [], {}, defaultdict(list)
    for fold in range(5):
        training = [line for line in lines if line['fold'] != fold]
        query = [line for line in lines if line['fold'] == fold]
        groups = sorted({line['group'] for line in training})
        original_fit = original['folds'][str(fold)]
        assert groups == original_fit['groups'] and not set(groups) & {line['group'] for line in query}
        model = spaces.frozen_models(original_fit, aged['fits'][str(fold)], audit)
        fitted = fit(model, [event for line in training for event in line['targets']], audit)
        fits[str(fold)] = dict(groups=groups, length=fitted[0].tolist(), extras=[v.tolist() for v in fitted[1]],
                               observed_levels=[sorted(v) for v in fitted[2]])
        for line in query:
            events = line['targets']
            terms = [scores(mass, event, fitted, audit) for mass, event in zip(final_masses(model, events), events, strict=True)]
            row = dict(source_index=line['source_index'], group=line['group'], locus=line['locus'],
                       glyphs=len(line['events']), targets=len(events), event_sha256=line['event_sha256'],
                       gains={key: math.fsum(term[0][i] for term in terms) for i, key in enumerate(MEASURES)},
                       fallback={field: sum(term[1][i] for term in terms) for i, field in enumerate(FIELDS)})
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key in MEASURES:
        groups = [dict(group=g, glyphs=sum(row['glyphs'] for row in rs), targets=sum(row['targets'] for row in rs),
                       gain_bits=math.fsum(row['gains'][key] for row in rs)) for g, rs in sorted(by_group.items())]
        primary = [dict(group=row['group'], glyphs=row['targets'], gain_bits=row['gain_bits'])
                   for row in groups if row['targets']]
        contrasts[key] = dict(groups=groups, endpoint=sampler(primary, 1223000 + index),
                              all_tail=sampler(groups, 1223000 + index))
    totals = dict(lines=len(rows), groups=len(by_group), glyphs=sum(row['glyphs'] for row in rows),
                  targets=sum(row['targets'] for row in rows),
                  fallback={field: sum(row['fallback'][field] for row in rows) for field in FIELDS})
    return dict(rows=rows, fits=fits, contrasts=contrasts, totals=totals)


def decide(summaries):
    def passes(key, direction=1):
        return all(direction * row[key]['mean'] > .005 and
                   (row[key]['low'] > 0 if direction == 1 else row[key]['high'] < 0) for row in summaries.values())

    first, third = passes('first_minus_base'), passes('third_back_minus_base')
    if first and passes('first_minus_third_back'):
        return 'FIRST_WINS'
    if third and passes('first_minus_third_back', -1):
        return 'THIRD_BACK_WINS'
    return {(True, True): 'BOTH_OVER_BASE', (True, False): 'FIRST_OVER_BASE',
            (False, True): 'THIRD_BACK_OVER_BASE', (False, False): 'NEITHER_OVER_BASE'}[first, third]


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1223_registration.json')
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
    consumed, outputs, summaries, totals, all_tail, gates, prepared = [], {}, {}, {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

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
        for view in base.VIEWS:
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            original, aged = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198')]
            lines, gate = prepare(frame, aged, view, audit)
            gates[view] = {key: gate[key] for key in ('total', 'groups_with_ten', 'ready')}
            prepared[view] = lines, original, aged
            output(f'{view}_readiness', gate)
        outcome = 'UNASSESSABLE_SUPPORT'
        if all(gate['ready'] for gate in gates.values()):
            for index, view in enumerate(base.VIEWS):
                result = evaluate(*prepared[view], index, audit, budget)
                totals[view] = result['totals']
                assert totals[view]['targets'] == gates[view]['total']
                summaries[view] = {key: value['endpoint']['summary'] for key, value in result['contrasts'].items()}
                all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
                output(view, result)
            outcome = decide(summaries)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals'] and gates == producer['gates']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       gates=gates, all_tail=all_tail, totals=totals, seconds=time.monotonic() - start,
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
