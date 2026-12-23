"""Test a line-break effect on a matched second-glyph prediction."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum, log2
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1268 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1270'
ROLES = ('break', 'space')
EXPECTED_LINKS = prior.EXPECTED_LINKS


def prepare(geometry, frame, split, folds, audit):
    admitted, excluded = {}, []
    for row in frame:
        ident = {k: row[k] for k in prior.IDENTITY}
        if row['group'] in base.EXCLUDED_GROUPS:
            excluded.append(dict(ident, reason='EXTERNAL_A2_FIT_GROUP'))
            continue
        words = [base.segment(word, audit) for word in row['line'].split(' ')]
        if any(word is None for word in words):
            excluded.append(dict(ident, reason='UNSUPPORTED_UNIT_IN_LINE'))
            continue
        assert row['locus'] not in admitted
        admitted[row['locus']] = dict(ident, first_two=words[:2], last=words[-1][-1])
    ledger = []
    for pred, locus in prior.joined(geometry, admitted, split, folds, audit):
        row = admitted[locus]
        entry = {k: row[k] for k in prior.IDENTITY}
        words = row['first_two']
        if len(words) < 2 or min(map(len, words)) < 2:
            ledger.append(dict(entry, predecessor=pred, targets=[], disposition='MISSING_PAIRED_SECOND_GLYPH'))
            continue
        terminals = admitted[pred]['last'], words[0][-1]
        targets = [dict(role=role, context=[last == 'y', word[0], min(len(word), 5)], glyph=word[1])
                   for role, last, word in zip(ROLES, terminals, words, strict=True)]
        ledger.append(dict(entry, predecessor=pred, targets=targets, disposition='ELIGIBLE_PAIR'))
    return dict(ledger=ledger, excluded=excluded,
                geometry_only=sorted({r['locus'] for r in geometry} - admitted.keys()),
                frame_only=sorted(admitted.keys() - {r['locus'] for r in geometry}))


def fit(ledger, audit):
    records = [(row['fold'], tuple(t['context']), t['role'], t['glyph']) for row in ledger for t in row['targets']]
    all_counts = Counter(r[1:] for r in records)
    if audit:
        return [all_counts-Counter(r[1:] for r in records if r[0] == fold) for fold in range(5)]
    return [Counter(r[1:] for r in records if r[0] != fold) for fold in range(5)]


def laws(target, counts, audit):
    context = tuple(target['context'])
    counts_by_role = [[counts[context, role, g] for g in base.UNITS] for role in ROLES]
    visits = list(map(sum, counts_by_role))
    pooled = [a+b for a, b in zip(*counts_by_role, strict=True)]
    n_total = sum(visits)
    prior = [Fraction(2*n+1, 2*n_total+len(base.UNITS)) for n in pooled]
    side = ROLES.index(target['role'])
    n_role = visits[side]
    if audit:
        components = [[Fraction(n, count+4) + Fraction(4, count+4)*p
                       for n, p in zip(observed, prior, strict=True)]
                      for observed, count in zip(counts_by_role, visits, strict=True)]
        separate = components[side]
        shared = [(a*(visits[0]+4)+b*(visits[1]+4))/(n_total+8)
                  for a, b in zip(*components, strict=True)]
    else:
        separate = [(n+4*p)/(n_role+4) for n, p in zip(counts_by_role[side], prior, strict=True)]
        shared = [(n+8*p)/(n_total+8) for n, p in zip(pooled, prior, strict=True)]
    assert all(sum(p) == 1 and min(p) > 0 for p in (shared, separate))
    return visits, shared, separate


def support(result, audit, budget):
    ledger = result['ledger']
    fits = fit(ledger, audit)
    kept, variable = [], []
    for row in ledger:
        budget()
        if not row['targets']:
            continue
        vectors = [laws(t, fits[row['fold']], audit) for t in row['targets']]
        row['off_fold_role_counts'] = [v[0] for v in vectors]
        if any(min(visits) < 2 for visits, _, _ in vectors):
            row['disposition'] = 'INSUFFICIENT_ROLE_CONTEXT'
            continue
        row['variable'] = any(a != b for _, a, b in vectors)
        kept.append((row, vectors))
        if row['variable']:
            variable.append(row)
    n_groups = len({r['group'] for r, _ in kept})
    n_variable_groups = len({r['group'] for r in variable})
    result['support'] = dict(links=len(ledger), eligible=sum(bool(r['targets']) for r in ledger),
                             pairs=len(kept), groups=n_groups, varying_pairs=len(variable),
                             varying_groups=n_variable_groups, passes=(len(kept) >= 100 and n_groups >= 15
                             and len(variable) >= 60 and n_variable_groups >= 10))
    return kept


def evaluate(result, kept, audit, index):
    by_group = defaultdict(list)
    scored = []
    for row, vectors in kept:
        pair = {}
        for target, (_, shared, separate) in zip(row['targets'], vectors, strict=True):
            i = base.UNITS.index(target['glyph'])
            p, q = shared[i], separate[i]
            pair[target['role']] = dict(shared=str(p), separate=str(q), gain_bits=log2(float(q/p)))
        by_group[row['group']].append(pair)
        scored.append(dict(locus=row['locus'], **pair))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for key, roles in (('paired', ROLES), *((role, (role,)) for role in ROLES)):
        groups = [dict(group=g, glyphs=len(rows)*len(roles),
                       gain_bits=fsum(r[role]['gain_bits'] for r in rows for role in roles))
                  for g, rows in sorted(by_group.items())]
        contrasts[key] = sampler(groups, 1270000+index)
    result.update(scored=scored, contrasts=contrasts)
    return {k: v['summary'] for k, v in contrasts.items()}


def decide(summaries):
    paired = [value['paired'] for value in summaries.values()]
    if all(r['mean'] > .01 and r['low'] > 0 for r in paired):
        return 'SEPARATE_ADVANTAGE'
    if all(r['mean'] < -.01 and r['high'] < 0 for r in paired):
        return 'SHARED_ADVANTAGE'
    return 'UNRESOLVED'


def run(audit, read, split, folds, expected_links, budget):
    results, kept, summaries = {}, {}, {}
    for view in base.VIEWS:
        geometry, frame = read(view)
        result = prepare(geometry, frame, split, folds, audit)
        assert len(result['ledger']) == expected_links[view]
        results[view] = result
        kept[view] = support(result, audit, budget)
    if all(r['support']['passes'] for r in results.values()):
        for i, view in enumerate(base.VIEWS):
            summaries[view] = evaluate(results[view], kept[view], audit, i)
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_BREAK_SUPPORT'
    return dict(outcome=outcome, results=results, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1270_registration.json')
    assert reg['sources'] == base.SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    paths = {f'results/E1190/{phase}/{view}_readiness.json.gz' for view in base.VIEWS}
    assert paths == set(reg['archives'][phase])
    allowed = dict(reg['sources'], **reg['archives'][phase])
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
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
        geometry = take(f'results/E1190/{phase}/{view}_readiness.json.gz')['rows']
        frame = take(f'results/E1165/v1/{view}/frame.json.gz')
        base.validate_frame(frame, split, folds, base.ALPHABET)
        return geometry, frame

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        result = run(audit, read, split, folds, EXPECTED_LINKS, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'break-specific second glyph')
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
    main('--audit' in sys.argv)
