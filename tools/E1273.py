"""Compare observed cut displacement to a fixed spelling reference."""

from collections import Counter, defaultdict
from itertools import accumulate, combinations, pairwise
import json
from math import exp, fsum, log
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1237 as paired
from tools.E1268 import archive

base, masks = paired.base, paired.masks
OUT = 'results/E1273'
EXPECTED = (470, 52, 22)


def spans(lengths, audit):
    left, right = [set(accumulate(seq[:-1])) for seq in lengths]
    n = sum(lengths[0])
    assert sum(lengths[1]) == n
    common = sorted({0, n} | (left & right))
    left, right = left-right, right-left
    if audit:
        for a, b in pairwise(common):
            yield a, b, sorted(c for c in left if a < c < b), sorted(c for c in right if a < c < b)
    else:
        cuts = iter(sorted(left | right))
        c = next(cuts, n)
        for a, b in pairwise(common):
            z, i = [], []
            while c < b:
                (z if c in left else i).append(c)
                c = next(cuts, n)
            yield a, b, z, i


def positions(n):
    return list(range(max(1, n-base.AGE_CAP), min(n-1, base.AGE_CAP)+1))


def prepare(frames, audit, expected):
    pairs, result = paired.matched_lines(frames, audit)
    old = result.pop('support')
    assert tuple(old[k] for k in ('matched', 'disputes', 'groups')) == expected
    ledger, candidates, training = [], [], []
    for left, right, disputed in pairs:
        if not disputed:
            training.append(left)
            continue
        lengths = [masks.control.word_lengths(row, audit) for row in (left, right)]
        for a, b, z, i in spans(lengths, audit):
            if not (z or i):
                continue
            possible = positions(b-a)
            status = 'ASYMMETRIC_OR_MULTIPLE'
            if len(z) == len(i) == 1:
                assert z[0]-a in possible and i[0]-a in possible
                status = 'USABLE' if len(possible) >= 3 else 'FIXED_DISTANCE'
            ident = {k: left[k] for k in ('locus', 'page', 'group', 'fold')}
            entry = dict(ident, source_indices=[left['source_index'], right['source_index']],
                         start=a, end=b, zl_cuts=z, it_cuts=i, disposition=status)
            ledger.append(entry)
            if status == 'USABLE':
                glyphs = left['glyphs']
                candidates.append((entry, glyphs[a:b], glyphs[a-1] if a else None))
    group_count = len({r['group'] for r, _, _ in candidates})
    fits = [sum(r['fold'] != fold for r in training) for fold in range(5)]
    support = dict(matched=old['matched'], disputes=old['disputes'], dispute_groups=old['groups'],
                   dispositions=dict(Counter(r['disposition'] for r in ledger)), candidates=len(candidates),
                   candidate_groups=group_count, common_fit_counts=fits,
                   passes=len(candidates) >= 10 and group_count >= 6 and min(fits) >= 100)
    result.update(span_ledger=ledger, support=support)
    return result, candidates, training


def cut_log(glyphs, split, prev, full, hazard, audit):
    n = len(glyphs)
    if audit:
        if prev is None:
            return masks.fixed_mask_log(glyphs, [split, n-split], full, hazard, base.AGE_CAP, True)
        plus = masks.fixed_mask_log([prev, *glyphs], [1, split, n-split], full, hazard, base.AGE_CAP, True)
        prefix = masks.fixed_mask_log([prev], [1], full, hazard, base.AGE_CAP, True)
        return plus-prefix
    size = full.shape[2]

    def word(a, b, context):
        logs = []
        for j in range(a, b):
            if j == a:
                if context is None:
                    y = glyphs[j]
                    factor = full[:size, size, y]
                    rate = hazard[:size, size, y]
                    logs.append(log(float((factor*(rate if b-a == 1 else 1-rate)).mean())))
                    continue
                cell = (context, size, glyphs[j])
            elif j == a+1:
                cell = (size, glyphs[j-1], glyphs[j])
            else:
                cell = tuple(glyphs[j-2:j+1])
            rate = 1. if j-a+1 == base.AGE_CAP else hazard[cell]
            logs.append(log(float(full[cell]*(rate if j == b-1 else 1-rate))))
        return fsum(logs)

    return word(0, split, prev)+word(split, n, glyphs[split-1])


def displacement(split_logs, observed, audit):
    shift = max(split_logs.values())
    weights = {x: exp(w-shift) for x, w in split_logs.items()}
    total = fsum(weights.values())
    p = {x: w/total for x, w in weights.items()}
    if audit:
        pairs = [(abs(a-b), pa*pb/2) for a, pa in p.items() for b, pb in p.items() if a != b]
    else:
        pairs = [(abs(a-b), p[a]*p[b]) for a, b in combinations(p, 2)]
    mass = fsum(prob for _, prob in pairs)
    expect = fsum(d*prob for d, prob in pairs)/mass
    below = fsum(prob for d, prob in pairs if d <= observed)/mass
    return dict(probabilities=p, unordered_pair_mass=mass, expected=expect, observed=observed,
                reference_cdf=below, gap=expect-observed)


def evaluate(result, candidates, training, audit, budget):
    by_group, scored = defaultdict(list), []
    models = {fold: masks.refit([r for r in training if r['fold'] != fold], audit) for fold in range(5)}
    for entry, glyphs, prev in candidates:
        budget()
        fit_groups = {r['group'] for r in training if r['fold'] != entry['fold']}
        assert entry['group'] not in fit_groups
        _, full, _, hazard = models[entry['fold']]
        logs = {x: cut_log(glyphs, x, prev, full, hazard, audit) for x in positions(len(glyphs))}
        observed = abs(entry['zl_cuts'][0]-entry['it_cuts'][0])
        score = displacement(logs, observed, audit)
        score['probabilities'] = {str(x): p for x, p in score['probabilities'].items()}
        scored.append(dict(entry, **score))
        by_group[entry['group']].append(score['gap'])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    groups = [dict(group=g, glyphs=len(rs), gain_bits=fsum(rs)) for g, rs in sorted(by_group.items())]
    aggregate = sampler(groups, 1273000)
    result.update(scored=scored, contrast=aggregate)
    return {'distance': aggregate['summary']}


def decide(summary):
    row = summary['distance']
    if row['mean'] > .25 and row['low'] > 0:
        return 'LOCALIZED_DISPUTE'
    if row['mean'] < -.25 and row['high'] < 0:
        return 'WIDER_DISPUTE'
    return 'UNRESOLVED'


def run(audit, read, budget, expected=EXPECTED):
    result, candidates, training = prepare([read(view) for view in base.VIEWS], audit, expected)
    summary = evaluate(result, candidates, training, audit, budget) if result['support']['passes'] else {}
    outcome = decide(summary) if summary else 'UNASSESSABLE_DISPLACEMENT_SUPPORT'
    return dict(outcome=outcome, results={'paired': result}, summaries=summary)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1273_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert not reg['archives'][phase]
    allowed = reg['sources']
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

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        rows = json.loads(archive.read_once(path, allowed[path]))
        base.validate_frame(rows, split, folds, base.ALPHABET)
        return rows

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'paired cut displacement')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, time.monotonic()-start)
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
