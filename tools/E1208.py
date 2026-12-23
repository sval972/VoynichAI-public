"""Exact equal-word expectations at two matched tail lags."""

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
from tools import E1182 as base, E1192 as address, E1194 as archive, E1204 as spaces, E1206 as repeats, E1207 as copy

OUT = 'results/E1208'
LAGS = ('near', 'far')


def kernels(first_cont, first_stop, second_cont, second_stop, cont, stop, audit):
    transition, adjacent = repeats.kernels(first_cont, first_stop, second_cont, second_stop, cont, stop, audit)
    suffix = repeats.suffix_forward if audit else repeats.suffix_backward
    same = suffix(second_cont, second_stop, cont, stop, 2)
    collision = first_stop[:, None, :] * first_stop[None, :, :] + np.einsum('bf,df,fc->bdc', first_cont, first_cont, same)
    n = len(transition)
    diagonal = np.einsum('bcc->b', collision)
    np.testing.assert_allclose(adjacent, diagonal, atol=1e-13)
    if audit:
        far = np.array([math.fsum(collision[b, d, c] * transition[c, d] for c in range(n) for d in range(n)) for b in range(n)])
    else:
        far = np.einsum('bdc,cd->b', collision, transition)
    assert np.all(collision >= 0) and np.all(collision.sum(axis=2) <= 1)
    assert np.all((far >= 0) & (far <= 1))
    return transition, adjacent, far


def expectation(transition, near, far, k, audit):
    assert k >= 2
    vectors = np.column_stack((transition @ near, far))
    if audit:
        powers = [np.linalg.matrix_power(transition, j) for j in range(k - 2)]
        return sum((matrix @ vectors for matrix in powers), start=np.zeros_like(vectors))
    value = np.zeros_like(vectors)
    for _ in range(k - 2):
        value += vectors
        vectors = transition @ vectors
    return value


def evaluate(lines, original, aged, copying, index, audit, budget):
    old = {r['source_index']: r for r in copying['rows']}
    assert len(old) == len(lines)
    rows, groups, fits = [], defaultdict(list), {}
    for fold in range(5):
        query = [r for r in lines if r['fold'] == fold]
        assert not {r['group'] for r in query} & set(original['folds'][str(fold)]['groups'])
        model = spaces.frozen_models(original['folds'][str(fold)], aged['fits'][str(fold)], audit)
        law = kernels(*repeats.word_factors(model, True), audit)
        fits[str(fold)] = {key: value.tolist() for key, value in zip(('T', 'R1', 'R2'), law)}
        expected = {}
        for line in query:
            prior = old[line['source_index']]
            assert all(prior[key] == line[key] for key in ('group', 'locus', 'fold'))
            events = line['events']
            digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
            assert digest == prior['event_sha256'] and len(events) == prior['glyphs']
            words, _ = copy.cut(events, audit)
            k = len(words)
            assert k == prior['words'] == line['supplied_tail_words'] and k - 2 == prior['opportunities']
            observed = {name: sum(words[i] == words[i - lag] for i in range(2, k)) for lag, name in enumerate(LAGS, 1)}
            assert all(value == prior['diagnostics'][name]['matches'] for name, value in observed.items())
            if k not in expected:
                expected[k] = expectation(*law, k, audit)
            state = address.INDEX[events[0][0][0]]
            means = {name: float(value) for name, value in zip(LAGS, expected[k][state])}
            row = dict(source_index=line['source_index'], locus=line['locus'], group=line['group'], event_sha256=digest,
                       opportunities=k - 2, observed=observed, expected=means,
                       residual={name: observed[name] - means[name] for name in LAGS})
            rows.append(row)
            groups[row['group']].append(row)
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    effects = {}
    for name in (*LAGS, 'near_minus_far'):
        data = []
        for g, rs in sorted(groups.items()):
            values = [r['residual'][name] if name in LAGS else r['residual']['near'] - r['residual']['far'] for r in rs]
            data.append(dict(group=g, glyphs=len(rs), gain_bits=math.fsum(values)))
        effects[name] = dict(groups=data, bootstrap=sampler(data, 1208000 + index))
    totals = dict(lines=len(rows), opportunities=sum(r['opportunities'] for r in rows),
                  observed={k: sum(r['observed'][k] for r in rows) for k in LAGS},
                  expected={k: math.fsum(r['expected'][k] for r in rows) for k in LAGS})
    return dict(fits=fits, rows=rows, effects=effects, totals=totals)


def decisions(summaries):
    both = all(v[k]['mean'] > .01 and v[k]['low'] > 0 for v in summaries.values() for k in LAGS)
    distance = [v['near_minus_far'] for v in summaries.values()]
    direction = 'UNRESOLVED_DISTANCE'
    if all(r['mean'] > .01 and r['low'] > 0 for r in distance):
        direction = 'NEAR_LARGER_DEFICIT'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in distance):
        direction = 'FAR_LARGER_DEFICIT'
    return ('BOTH_LAGS_UNDERPREDICT' if both else 'UNRESOLVED'), direction


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1208_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        for path, digest in old['outputs'].items():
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
        return json.loads(archive.read_once(path, allowed[path]))

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prior = base.load('data/metadata/E1207_exposure_and_closure.json')[phase]['totals']
        for i, view in enumerate(base.VIEWS):
            frame = read(f'results/E1165/v1/{view}/frame.json.gz')
            base.validate_frame(frame, split, folds, base.ALPHABET)
            lines, excluded = base.project(frame, audit)
            original, aged, copying = [read(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193', 'E1198', 'E1207')]
            assert excluded == original['excluded']
            result = evaluate(lines, original, aged, copying, i, audit, budget)
            result['excluded'] = excluded
            totals[view] = result['totals']
            assert totals[view]['observed'] == prior[view]['matches']
            assert all(totals[view][k] == prior[view][k] for k in ('lines', 'opportunities'))
            summaries[view] = {name: z['bootstrap']['summary'] for name, z in result['effects'].items()}
            path = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                base.near(result, base.readgz(f'{OUT}/producer/{view}.json.gz'), 'results')
            base.write(path, result, True)
            outputs[path] = base.sha(path)
            output_bytes += (ROOT / path).stat().st_size
            budget()
        assert set(consumed) == set(allowed)
        outcome, direction = decisions(summaries)
        if audit:
            assert outcome == old['outcome'] and direction == old['direction']
            base.near(summaries, old['summaries'], 'summaries')
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, direction=direction,
                       summaries=summaries, totals=totals, seconds=time.monotonic() - start,
                       sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
