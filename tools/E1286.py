"""Compare matched lag-one and lag-two variant incidence."""

from collections import Counter, defaultdict
import hashlib
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1285 as prior

base, archive, address, spaces = prior.base, prior.archive, prior.address, prior.spaces
OUT = 'results/E1286'


def prepare(frame, aged, audit, budget):
    lines, excluded = base.project(frame, audit)
    saved = {row['source_index']: row for row in aged['rows']}
    raw = {row['source_index']: row['line'] for row in frame}
    assert len(lines) == len(aged['rows']) == len(saved)
    cases, groups, distinct_groups = [], set(), set()
    distinct = 0
    dispositions = Counter()
    for line in lines:
        budget()
        ident = {k: line[k] for k in prior.prior.prior.IDENTITY}
        old = saved[line['source_index']]
        assert all(old[k] == val for k, val in ident.items())
        events = line['events']
        digest = hashlib.sha256(json.dumps(events, separators=(',', ':')).encode('ascii')).hexdigest()
        assert digest == old['event_sha256'] and len(events) == old['events']
        tail, _ = prior.prior.prior.common.cut(events, audit)
        first = tuple(base.segment(raw[line['source_index']].split(' ', 1)[0], audit))
        assert first[-1] == events[0][0][0] and len(tail) == old['supplied_tail_words']
        words = [first, *tail]
        for i, (far, near, target) in enumerate(zip(words, words[1:], words[2:]), 2):
            n = len(target)
            if len(far) != n or len(near) != n:
                dispositions['DIFFERENT_LENGTH'] += 1
            elif n < 3:
                dispositions['TOO_SHORT'] += 1
            else:
                dispositions['ELIGIBLE'] += 1
                groups.add(line['group'])
                if far != near:
                    distinct += 1
                    distinct_groups.add(line['group'])
                cases.append((dict(ident, word_index=i, length=n), far, near, target))
    support = dict(lines=len(lines), cases=len(cases), groups=len(groups), distinct_donors=distinct,
                   distinct_groups=len(distinct_groups), dispositions=dict(dispositions),
                   passes=len(cases) >= 150 and len(groups) >= 15
                   and distinct >= 80 and len(distinct_groups) >= 12)
    return dict(support=support, excluded=excluded, eligible=[r for r, *_ in cases]), cases


def factors(model, n, cap):
    _, full, ages, hazard = model
    assert 1 <= n <= cap
    for age in range(1, n+1):
        emission = full
        if age in ages:
            emission = np.zeros_like(full)
            emission[:-1, :-1, :] = ages[age]
        stop = 1. if age == cap else hazard
        yield emission * (stop if age == n else 1-stop)


def forward(donor, context, weights):
    """Propagate mass by mismatches so far, plus unrestricted mass."""
    d, _, v = weights[0].shape
    state = np.zeros((4, d, d))
    state[[0, 3], context, v] = 1
    for glyph, factor in zip(donor, weights, strict=True):
        mass = np.einsum('mij,ijk->mjk', state, factor)
        updated = np.zeros_like(state)
        updated[1:3, :, :v] = mass[:2]
        updated[:3, :, glyph] = mass[:3, :, glyph]
        updated[3, :, :v] = mass[3]
        state = updated / updated[3].max()
    totals = state.sum(axis=(1, 2))
    return totals[:3] / totals[3]


def backward(donor, context, weights):
    """Propagate mass by mismatches remaining from each incoming state."""
    d, _, v = weights[0].shape
    suffix = np.zeros((4, d, d))
    suffix[[0, 3]] = 1
    for glyph, factor in zip(reversed(donor), reversed(weights), strict=True):
        match = factor[:, :, glyph]
        off = factor.copy()
        off[:, :, glyph] = 0
        updated = np.empty_like(suffix)
        updated[:3] = match[None, :, :] * suffix[:3, None, :, glyph]
        updated[1:3] += np.einsum('ijk,mjk->mij', off, suffix[:2, :, :v])
        updated[3] = np.einsum('ijk,jk->ij', factor, suffix[3, :, :v])
        suffix = updated / updated[3].max()
    totals = suffix[:, context, v]
    return totals[:3] / totals[3]


def evaluate(result, cases, original, aged, audit, index, budget):
    models = {f: spaces.frozen_models(original['folds'][str(f)], aged['fits'][str(f)], audit) for f in range(5)}
    fitting = {f: set(original['folds'][str(f)]['groups']) for f in range(5)}
    rows, groups = [], defaultdict(list)
    kernel, cache = {}, {}
    recurrence = backward if audit else forward
    for entry, far, near, target in cases:
        budget()
        fold, group, n = entry['fold'], entry['group'], entry['length']
        assert group not in fitting[fold]
        context = address.INDEX[near[-1]]
        if (fold, n) not in kernel:
            kernel[fold, n] = tuple(factors(models[fold], n, base.AGE_CAP))
        predicted, observed = {}, {}
        for name, donor in (('near', near), ('far', far)):
            key = fold, context, donor
            if key not in cache:
                ids = tuple(address.INDEX[glyph] for glyph in donor)
                mass = recurrence(ids, context, kernel[fold, n])
                assert np.all(mass > 0) and mass.sum() <= 1 + 1e-12
                cache[key] = mass.tolist()
            predicted[name] = cache[key]
            observed[name] = sum(a != b for a, b in zip(donor, target, strict=True))
        delta = (int(observed['near'] in (1, 2)) - int(observed['far'] in (1, 2))
                 - fsum(predicted['near'][1:]) + fsum(predicted['far'][1:]))
        groups[group].append(delta)
        rows.append(dict(entry, far=list(far), near=list(near), target=list(target),
                         expected=predicted, observed=observed, delta=delta))
    data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(rs)) for g, rs in sorted(groups.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrast = sampler(data, 1286000+index)
    totals = {lag: {str(k): dict(observed=sum(r['observed'][lag] == k for r in rows),
                                expected=fsum(r['expected'][lag][k] for r in rows))
                    for k in (0, 1, 2)} for lag in ('near', 'far')}
    result.update(scored=rows, contrast=contrast, totals=totals)
    return contrast['summary']


def decide(summaries):
    if not summaries:
        return 'UNASSESSABLE_INCIDENCE_SUPPORT'
    if all(r['mean'] > .01 and r['low'] > 0 for r in summaries.values()):
        return 'NEAR_EXCESS'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in summaries.values()):
        return 'FAR_EXCESS'
    return 'UNRESOLVED'


def run(audit, read, budget):
    prepared = {}
    for view in base.VIEWS:
        frame, original, aged = read(view)
        prepared[view] = (*prepare(frame, aged, audit, budget), original, aged)
    results = {v: value[0] for v, value in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (view, value) in enumerate(prepared.items()):
            summaries[view] = evaluate(*value, audit, i, budget)
    return dict(outcome=decide(summaries), results=results, summaries=summaries)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1286_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/{study}/{phase}/{view}.json.gz' for study in ('E1193','E1198') for view in base.VIEWS}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def take(path):
        assert path in allowed and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, allowed[path]))

    def read(view):
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        original, aged = [take(f'results/{study}/{phase}/{view}.json.gz') for study in ('E1193','E1198')]
        return frame, original, aged

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'matched substitution incidence')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = prior.receipt(result, audit, outputs, consumed, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv, '--preflight' in sys.argv)
