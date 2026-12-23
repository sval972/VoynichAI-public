"""Predict the first glyph from nested local and distal word information."""

from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1240 as native

base = native.base
opened = native.opened
OUT = 'results/E1243'
ALPHA = 4
METRICS = ('distal', 'fourth')


def keys(row):
    word = row['word']
    shared = len(word), word[1:3], word[-1], row['terminal']
    local = shared, row['previous']
    fourth = local, word[3]
    full = fourth, word[4:-1]
    return shared, local, fourth, full


def fit(rows, audit):
    models = [defaultdict(Counter) for _ in range(4)]
    if audit:
        for i, model in enumerate(models):
            counts = Counter((keys(row)[i], row['word'][0]) for row in rows)
            for (key, glyph), count in counts.items():
                model[key][glyph] = count
    else:
        for row in rows:
            for key, model in zip(keys(row), models, strict=True):
                model[key][row['word'][0]] += 1
    return models


def predict(row, models):
    glyph = row['word'][0]
    p = 1/len(base.UNITS)
    probabilities, support = [], []
    for key, model in zip(keys(row), models, strict=True):
        counts = model.get(key, {})
        n = sum(counts.values())
        p = (counts.get(glyph, 0) + ALPHA*p)/(n+ALPHA)
        probabilities.append(p)
        support.append(n)
    return probabilities[1:], support[1:]


def prepare(frame, audit):
    words, excluded = native.project(frame, audit)
    eligible = [row for row in words if len(row['word']) >= 6]
    models = [fit([row for row in eligible if row['fold'] != fold], audit) for fold in range(5)]
    supported = [row for row in eligible if keys(row)[-1] in models[row['fold']][-1]]
    groups = len({row['group'] for row in supported})
    support = dict(eligible=len(eligible), supported=len(supported), groups=groups,
                   passes=len(supported) >= 100 and groups >= 12)
    return eligible, models, dict(support=support, excluded=excluded)


def evaluate(eligible, models, result, index, audit):
    groups, records = defaultdict(list), []
    for row in eligible:
        probabilities, support = predict(row, models[row['fold']])
        local, fourth, full = map(math.log2, probabilities)
        record = dict(native.occurrence_id(row), target=row['word'][0], support=support,
                      log_probabilities=[local, fourth, full],
                      gains=dict(distal=full-fourth, fourth=fourth-local))
        records.append(record)
        groups[row['group']].append(record)
    group_results = [dict(group=group, words=len(rows),
                          gains={key: math.fsum(r['gains'][key] for r in rows) for key in METRICS})
                     for group, rows in sorted(groups.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {key: sampler([dict(glyphs=g['words'], gain_bits=g['gains'][key]) for g in group_results],
                               1243000 + index) for key in METRICS}
    assert sum(r['support'][-1] > 0 for r in records) == result['support']['supported']
    return dict(result, records=records, groups=group_results, contrasts=contrasts)


def decision(summaries):
    rows = [row['distal'] for row in summaries.values()]
    if all(row['mean'] > .005 and row['low'] > 0 for row in rows):
        return 'DISTAL_ONSET_GAIN'
    if all(row['mean'] < -.005 and row['high'] < 0 for row in rows):
        return 'DISTAL_ONSET_LOSS'
    if all(row['low'] >= -.003 and row['high'] <= .003 for row in rows):
        return 'DISTAL_ONSET_EQUIVALENT'
    return 'UNRESOLVED'



def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1243_registration.json')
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
        assert time.monotonic() - start < 300 and output_bytes < 32 * 1024**2

    def read(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prepared, supports = [], {}
        for index, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            eligible, models, result = prepare(frame, audit)
            supports[view] = result['support']
            prepared.append((index, view, eligible, models, result))
        sufficient = all(support['passes'] for support in supports.values())
        for index, view, eligible, models, result in prepared:
            if sufficient:
                result = evaluate(eligible, models, result, index, audit)
            totals[view] = dict(eligible=result['support']['eligible'], scored=len(result.get('records', [])))
            summaries[view] = {name: item['summary'] for name, item in result.get('contrasts', {}).items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        outcome = decision(summaries) if sufficient else 'UNASSESSABLE_DISTAL_SUPPORT'
        assert set(consumed) == set(allowed)
        if audit:
            base.near(summaries, producer['summaries'], 'summaries')
            assert outcome == producer['outcome'] and totals == producer['totals'] and supports == producer['support']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       totals=totals, support=supports, seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
