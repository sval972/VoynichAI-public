"""Test glyph-pair interactions at matched causal within-word positions."""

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
from tools import E1182 as base, E1192 as address, E1193 as interior, E1194 as archives

OUT = 'results/E1198'
AGES = tuple(range(3, 8))
CONTRASTS = {'age_full_minus_age_sep': (3, 2), 'age_sep_minus_pooled_sep': (2, 0),
             'pooled_full_minus_age_sep': (1, 2), 'pooled_full_minus_pooled_sep': (1, 0)}


def age_cubes(lines, audit):
    size = len(base.UNITS)
    cubes = np.zeros((len(AGES), size, size, size), dtype=int)
    if audit:
        counts = Counter((age, cell) for line in lines for cell, age, _ in line['events'] if age in AGES)
        for (age, cell), n in counts.items():
            cubes[(age - AGES[0], *(address.INDEX[g] for g in cell))] = n
    else:
        for line in lines:
            for (left, right, glyph), age, _ in line['events']:
                if age in AGES:
                    cubes[age - AGES[0], address.INDEX[left], address.INDEX[right], address.INDEX[glyph]] += 1
    return cubes


def fit_position(counts, prior, audit):
    assert np.all(prior > 0) and np.max(np.abs(prior.sum(axis=2) - 1)) < 1e-14
    return address.probability_tables(counts + 4 * prior, audit)[1:]


def fit(lines, audit):
    tables, stop, visits, _ = address.fit(lines, audit)
    pooled_full = tables[2]
    pooled_sep = interior.hybrid_table(visits, pooled_full, audit)[:-1, :-1]
    counts = age_cubes(lines, audit)
    positions = {age: fit_position(cube, pooled_sep, audit) for age, cube in zip(AGES, counts)}
    return pooled_full, pooled_sep, stop, positions, counts


def glyph_probabilities(cell, age, model):
    full, sep, _, positions, _ = model
    if age not in positions:
        return (full[cell],) * 4
    positioned = positions[age]
    return sep[cell], full[cell], positioned[(0, *cell)], positioned[(1, *cell)]


def score(line, model, audit):
    glyphs = [[] for _ in range(4)]
    stop_terms = []
    by_age = {age: [] for age in AGES}
    for cell, age, stop in line['events']:
        assert 1 <= age < base.AGE_CAP
        i = tuple(address.INDEX[g] for g in cell)
        probs = glyph_probabilities(i, age, model)
        for terms, p in zip(glyphs, probs):
            terms.append(math.log2(p))
        h = model[2][i]
        stop_terms.append(math.log2(h) if stop else math.log1p(-h) / math.log(2))
        if age in AGES:
            by_age[age].append(math.log2(probs[3]) - math.log2(probs[2]) if audit else math.log2(probs[3] / probs[2]))
    identity = {key: value for key, value in line.items() if key != 'events'}
    event_hash = hashlib.sha256(json.dumps(line['events'], separators=(',', ':')).encode('ascii')).hexdigest()
    totals = list(map(math.fsum, glyphs))
    by_age = [dict(age=age, n=len(terms), bits=math.fsum(terms)) for age, terms in by_age.items()]
    assert abs(math.fsum(r['bits'] for r in by_age) - (totals[3] - totals[2])) < 1e-9
    return dict(identity, events=len(stop_terms), event_sha256=event_hash, stop_bits=math.fsum(stop_terms),
                glyph_bits=totals, by_age=by_age)


def prepare(frame, view, audit, budget):
    lines, excluded = base.project(frame, audit)
    expected = {'ZL_EVA': (670, 42, 22792), 'IT_EVA': (1467, 44, 53168)}[view]
    assert (len(lines), len({r['group'] for r in lines}), sum(len(r['events']) for r in lines)) == expected
    models, fit_groups = {}, {}
    for fold in range(5):
        fitting = [line for line in lines if line['fold'] != fold]
        fit_groups[fold] = sorted({line['group'] for line in fitting})
        assert not set(fit_groups[fold]) & {r['group'] for r in lines if r['fold'] == fold}
        models[fold] = fit(fitting, audit)
        budget()
    by_group = Counter({line['group']: 0 for line in lines})
    masses = {fold: model[-1].sum(axis=3) for fold, model in models.items()}
    for line in lines:
        cube = masses[line['fold']]
        by_group[line['group']] += sum(cube[age - AGES[0], address.INDEX[l], address.INDEX[r]] >= 5
                                      for (l, r, _), age, _ in line['events'] if age in AGES)
    events = int(sum(by_group.values()))
    groups = sum(int(v >= 10) for v in by_group.values())
    support = dict(events=events, groups=groups, by_group={k: int(v) for k, v in by_group.items()},
                   ready=events >= 600 and groups >= 20)
    return lines, excluded, models, fit_groups, support


def evaluate(lines, models, fit_groups, view_index, audit):
    grouped = defaultdict(list)
    records = []
    for line in lines:
        row = score(line, models[line['fold']], audit)
        records.append(row)
        grouped[line['group']].append(row)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for name, (upper, lower) in CONTRASTS.items():
        groups = [dict(group=g, glyphs=sum(r['events'] for r in rs),
                       gain_bits=math.fsum(r['glyph_bits'][upper] - r['glyph_bits'][lower] for r in rs))
                  for g, rs in sorted(grouped.items())]
        contrasts[name] = dict(groups=groups, bootstrap=sampler(groups, 1198000 + view_index))
    ages = [dict(age=age, events=sum(r['by_age'][i]['n'] for r in records),
                 bits=math.fsum(r['by_age'][i]['bits'] for r in records)) for i, age in enumerate(AGES)]
    fits = {str(fold): dict(groups=fit_groups[fold], counts=model[-1].tolist()) for fold, model in models.items()}
    return dict(fits=fits, rows=records, contrasts=contrasts, ages=ages)


def decision(summaries):
    if all(r['age_full_minus_age_sep']['mean'] > .005 and r['age_full_minus_age_sep']['low'] > 0
           for r in summaries.values()):
        return 'POSITION_MATCHED_JOINT_ADVANTAGE'
    if all(r['age_sep_minus_pooled_sep']['mean'] > .005 and r['age_sep_minus_pooled_sep']['low'] > 0 and
           r['age_full_minus_age_sep']['high'] < .005 and r['pooled_full_minus_age_sep']['high'] < .005
           for r in summaries.values()):
        return 'POSITION_SUFFICIENT'
    return 'UNRESOLVED'


def compare(result, saved):
    assert result['fits'] == saved['fits']
    base.near(result['rows'], saved['rows'], 'rows')
    base.near(result['ages'], saved['ages'], 'ages')
    for key, record in result['contrasts'].items():
        old = saved['contrasts'][key]
        base.near(record['bootstrap'], old['bootstrap'], 'bootstrap')
        for a, b in zip(record['groups'], old['groups'], strict=True):
            assert a['group'] == b['group'] and a['glyphs'] == b['glyphs']
            assert abs(a['gain_bits'] - b['gain_bits']) < 2e-8


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1198_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        prior = base.load(f'{OUT}/producer_complete.json')
        for path, digest in prior['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=base.SOURCES, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, prepared, gates, summaries = [], {}, {}, {}, {}
    output_bytes = 0

    def budget():
        assert time.monotonic() - start < 600 and output_bytes < 128 * 1024**2

    def output(name, data):
        nonlocal output_bytes
        path = f'{OUT}/{phase}/{name}.json.gz'
        if audit:
            saved = base.readgz(f'{OUT}/producer/{name}.json.gz')
            if 'fits' in data:
                compare(data, saved)
            else:
                assert data == saved
        base.write(path, data, True)
        outputs[path] = base.sha(path)
        output_bytes += (ROOT / path).stat().st_size
        budget()

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        for view in base.VIEWS:
            path = f'results/E1165/v1/{view}/frame.json.gz'
            consumed.append(path)
            frame = json.loads(archives.read_once(path, base.SOURCES[path]))
            original = base.validate_frame(frame, split, folds, base.ALPHABET)
            lines, excluded, models, groups, support = prepare(frame, view, audit, budget)
            prepared[view] = lines, models, groups
            gates[view] = support
            output(f'{view}_readiness', dict(original=original, excluded=excluded, support=support))
        outcome = 'UNASSESSABLE_SUPPORT'
        age_results = {}
        if all(gate['ready'] for gate in gates.values()):
            for i, view in enumerate(base.VIEWS):
                result = evaluate(*prepared[view], i, audit)
                output(view, result)
                summaries[view] = {k: v['bootstrap']['summary'] for k, v in result['contrasts'].items()}
                age_results[view] = result['ages']
            outcome = decision(summaries)
        if audit:
            base.near(summaries, prior['summaries'], 'summaries')
            assert outcome == prior['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       ages=age_results, gates=gates, seconds=time.monotonic() - start, sources_consumed=consumed,
                       output_bytes=output_bytes, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k not in ('outputs', 'gates', 'ages')}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
