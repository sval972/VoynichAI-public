"""Compute the native stopping law's expected fixed word-edge score."""

from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1210 as latent, E1213 as edge
from tools.E1210 import address, archive, base, spaces

OUT = 'results/E1217'
LENGTHS = tuple(range(6, 13))
MEASURES = ('observed', 'expected', 'residual')


def clock_rewards(length, tables):
    rewards = {}
    n = tables.shape[-1]
    for start in range(3, length - 1):
        end = length + 1 - start
        if start != end and edge.matched.eligible(start, end):
            logratio = np.zeros((n + 1, n + 1, n))
            logratio[:n, :n] = np.log2(tables[1, end - 3]) - np.log2(tables[0, start - 3])
            rewards[start] = logratio
    return rewards


def branches(length, model):
    _, full, ages, hazard = model
    n = full.shape[-1]
    result = []
    for age in range(1, length + 1):
        emission = full
        if age in ages:
            emission = full.copy()
            emission[:n, :n] = ages[age]
        stop = 1 if length == base.AGE_CAP else hazard
        result.append(emission * (stop if age == length else 1 - hazard))
    return result


def backward_reward(transitions, rewards):
    n = transitions[0].shape[-1]
    mass = transitions[-1].sum(axis=2)
    values = np.zeros_like(mass)
    for age in range(len(transitions) - 1, 0, -1):
        branch = transitions[age - 1]
        following = mass[:, :n]
        values = np.einsum('abc,bc->ab', branch, values[:, :n])
        if age in rewards:
            values += np.einsum('abc,abc,bc->ab', branch, rewards[age], following)
        mass = np.einsum('abc,bc->ab', branch, following)
    probability = mass[:n, n]
    assert np.all(probability > 0)
    return probability, values[:n, n] / probability


def prefix_reward(transitions, rewards):
    n = transitions[0].shape[-1]
    suffix = [transitions[-1].sum(axis=2)]
    for branch in reversed(transitions[:-1]):
        suffix.append((branch * suffix[-1][:, :n]).sum(axis=2))
    suffix.reverse()
    probability = suffix[0][:n, n]
    assert np.all(probability > 0)
    prefix = np.zeros((n, n + 1, n + 1))
    prefix[np.arange(n), np.arange(n), n] = 1
    values = np.zeros(n)
    for age, branch in enumerate(transitions[:-1], 1):
        if age in rewards:
            completed = branch * suffix[age][:, :n]
            assert np.max(np.abs(np.einsum('xab,abc->x', prefix, completed) / probability - 1)) < 1e-12
            values += np.einsum('xab,abc->x', prefix, completed * rewards[age])
        prefix[:, :, :n] = np.einsum('xab,abc->xbc', prefix, branch)
        prefix[:, :, n] = 0
    assert np.max(np.abs(np.einsum('xab,abc->x', prefix, transitions[-1]) / probability - 1)) < 1e-12
    return probability, values / probability


def clock_tables(fit, audit):
    prior = address.probability_tables(np.asarray(fit['pooled']) + .5, audit)[1]
    counts = np.asarray(fit['counts'])
    assert np.array_equal(counts[0].sum(axis=0), counts[1].sum(axis=0))
    return np.array([[edge.matched.position.fit_position(cube, prior, audit)[0] for cube in side]
                     for side in counts])


def word_inputs(events):
    initial = None
    for cell, age, stop in events:
        if age == 1:
            assert initial is None and cell[1] == base.SPACE
            initial = address.INDEX[cell[0]]
        if stop:
            assert initial is not None
            yield initial, age
            initial = None
    assert initial is None


def evaluate(frame, original, aged, clocks, index, audit, budget):
    lines, excluded = base.project(frame, audit)
    baseline = {row['source_index']: row for row in aged['rows']}
    observed = {row['source_index']: row for row in clocks['rows']}
    assert len(lines) == len(baseline) == len(observed)
    rows, by_group = [], defaultdict(list)
    expectation = backward_reward if audit else prefix_reward
    for fold in range(5):
        query = [line for line in lines if line['fold'] == fold]
        original_fit, clock_fit = original['folds'][str(fold)], clocks['fits'][str(fold)]
        assert set(original_fit['groups']) == set(clock_fit['groups'])
        assert not set(original_fit['groups']) & {line['group'] for line in query}
        model = spaces.frozen_models(original_fit, aged['fits'][str(fold)], audit)
        tables = clock_tables(clock_fit, audit)
        rewards = {length: clock_rewards(length, tables) for length in LENGTHS}
        by_length = {length: expectation(branches(length, model), rewards[length])[1] for length in LENGTHS}
        for line in query:
            key = line['source_index']
            old, obs = baseline[key], observed[key]
            assert all(old[name] == obs[name] == line[name] for name in ('group', 'locus'))
            events = line['events']
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert digest == old['event_sha256'] and len(events) == obs['glyphs'] and line['fold'] == old['fold']
            contexts = list(word_inputs(events))
            assert len(contexts) == line['supplied_tail_words']
            selected = [(initial, length) for initial, length in contexts if length in by_length]
            shifted = sum(len(rewards[length]) for _, length in selected)
            assert shifted == obs['shifted']
            actual = -obs['gains']['start_minus_end']
            predicted = math.fsum(by_length[length][initial] for initial, length in selected)
            row = dict(source_index=key, locus=line['locus'], group=line['group'], event_sha256=digest,
                       glyphs=len(events), shifted=shifted, observed=actual, expected=predicted, residual=actual-predicted)
            rows.append(row)
            by_group[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for name in MEASURES:
        groups = [dict(group=group, glyphs=sum(row['glyphs'] for row in records),
                       shifted=sum(row['shifted'] for row in records),
                       gain_bits=math.fsum(row[name] for row in records)) for group, records in sorted(by_group.items())]
        primary = [dict(group=row['group'], glyphs=row['shifted'], gain_bits=row['gain_bits'])
                   for row in groups if row['shifted']]
        contrasts[name] = dict(groups=groups, shifted=sampler(primary, 1217000 + index),
                               all_tail=sampler(groups, 1217000 + index))
    totals = dict(lines=len(rows), groups=len(by_group), glyphs=sum(row['glyphs'] for row in rows),
                  shifted=sum(row['shifted'] for row in rows))
    return dict(rows=rows, totals=totals, excluded=excluded, contrasts=contrasts)


def decide(summaries):
    cells = [view['residual'] for view in summaries.values()]
    if all(cell['mean'] > .005 and cell['low'] > 0 for cell in cells):
        return 'POSITIVE_RESIDUAL'
    if all(cell['mean'] < -.005 and cell['high'] < 0 for cell in cells):
        return 'NEGATIVE_RESIDUAL'
    if all(cell['low'] >= -.005 and cell['high'] <= .005 for cell in cells):
        return 'EQUIVALENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1217_registration.json')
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
            base.validate_frame(frame, split, folds, base.ALPHABET)
            original, aged, clocks = [read(f'results/{study}/{phase}/{view}.json.gz')
                                     for study in ('E1193', 'E1198', 'E1213')]
            result = evaluate(frame, original, aged, clocks, index, audit, budget)
            totals[view] = result['totals']
            expected = {'ZL_EVA': (670, 42, 22792, 3108), 'IT_EVA': (1467, 44, 53168, 6808)}[view]
            assert tuple(totals[view][key] for key in ('lines', 'groups', 'glyphs', 'shifted')) == expected
            summaries[view] = {key: value['shifted']['summary'] for key, value in result['contrasts'].items()}
            all_tail[view] = {key: value['all_tail']['summary'] for key, value in result['contrasts'].items()}
            old_mean = clocks['contrasts']['start_minus_end']['shifted']['summary']['mean']
            assert abs(summaries[view]['observed']['mean'] + old_mean) < 1e-12
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), view)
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
