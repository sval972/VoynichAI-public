"""Isolate same-page mixture weights in the saved E1268 comparison."""

from collections import defaultdict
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
OUT = 'results/E1269'
MODELS = ('page', 'common', 'reset')
CONTRASTS = (('page', 'common'), ('page', 'reset'), ('common', 'reset'))


def rates(ledger, audit):
    def fraction(flags):
        return Fraction(sum(flags), len(flags))

    if audit:
        counts = [(sum(row['flag'] for row in ledger if row['fold'] == f),
                   sum(row['fold'] == f for row in ledger)) for f in range(5)]
        yes, total = map(sum, zip(*counts, strict=True))
        return [Fraction(yes-y, total-n) for y, n in counts]
    return [fraction([row['flag'] for row in ledger if row['fold'] != f]) for f in range(5)]


def mix(p0, p1, rate, audit):
    if audit:
        y, n = rate.numerator, rate.denominator
        return [(a*(n-y)+b*y)/n for a, b in zip(p0, p1, strict=True)]
    return [a+rate*(b-a) for a, b in zip(p0, p1, strict=True)]


def vectors(row, counts, rate, audit):
    if audit:
        ctx = row['opening'], row['length_bin']
        v0, v1 = ([counts[*ctx, flag, g] for g in base.UNITS] for flag in (False, True))
        total = sum(v0)+sum(v1)
        reset = [Fraction(a+b, 1)+Fraction(1, 2) for a, b in zip(v0, v1, strict=True)]
        reset = [p/(total+Fraction(len(base.UNITS), 2)) for p in reset]
        p0, p1 = ([(n+4*p)/(sum(ns)+4) for n, p in zip(ns, reset, strict=True)] for ns in (v0, v1))
        page = mix(p0, p1, Fraction(row['other_y'], row['other_links']), audit) if row['other_links'] else reset
    else:
        p0, page, reset = prior.probabilities(dict(row, flag=False), counts, False)
        p1 = prior.probabilities(dict(row, flag=True), counts, False)[0]
    common = mix(p0, p1, rate, audit)
    models = dict(page=page, common=common, reset=reset)
    assert all(sum(ps) == 1 and min(ps) > 0 for ps in models.values())
    return models, p1 if row['flag'] else p0


def prepare(source, split, folds, audit, budget):
    ledger = source['ledger']
    assert len(ledger) == source['support']['links']
    by_locus = {row['locus']: row for row in ledger}
    assert len(by_locus) == len(ledger)
    by_page = defaultdict(list)
    for row in ledger:
        group, page = row['group'], row['page']
        assert split[group]['split'] == 'train' and page in split[group]['pages']
        assert row['fold'] == folds[group] and type(row['flag']) is bool
        assert row['opening'] in base.UNITS
        assert (row['target'] is None and row['length_bin'] == 1 or
                row['target'] in base.UNITS and 2 <= row['length_bin'] <= 5)
        by_page[page].append(row)
    for rows in by_page.values():
        n, y = len(rows), sum(r['flag'] for r in rows)
        assert all((r['other_links'], r['other_y']) == (n-1, y-r['flag']) for r in rows)
    cases = [row for row in ledger if row['target'] is not None]
    original = {row['locus']: row['vectors'] for row in source['scored']}
    assert len(cases) == len(original) == len(source['scored']) == source['support']['eligible']
    fit, mixtures = prior.fit(cases, audit), rates(ledger, audit)
    retained, no_donor, informative = [], [], set()
    variable = 0
    for row in cases:
        budget()
        f, locus = row['fold'], row['locus']
        models, near = vectors(row, fit[f], mixtures[f], audit)
        exact = {k: list(map(str, v)) for k, v in dict(models, near=near).items() if k != 'common'}
        assert exact == original[locus], locus
        if not row['other_links']:
            no_donor.append(locus)
            continue
        different = models['page'] != models['common']
        variable += different
        if different:
            informative.add(row['group'])
        retained.append((row, models, different))
    groups = {row['group'] for row, _, _ in retained}
    assert len(retained) == source['support']['with_page_donor']
    support = dict(targets=len(retained), groups=len(groups), varying_vectors=variable,
                   varying_groups=len(informative), verified_original_vectors=len(cases),
                   passes=len(retained) >= 100 and len(groups) >= 15 and variable >= 60 and len(informative) >= 10)
    identities = [dict(locus=r['locus'], group=r['group'], fold=r['fold'], varying=d,
                       page_weight=str(Fraction(r['other_y'], r['other_links'])), common_weight=str(mixtures[r['fold']]))
                  for r, _, d in retained]
    result = dict(support=support, weights=list(map(str, mixtures)), no_page_donor=no_donor,
                  identities=identities)
    return result, retained


def evaluate(result, retained, audit, index):
    scored, groups = [], defaultdict(list)
    for row, models, _ in retained:
        i = base.UNITS.index(row['target'])
        p = {name: v[i] for name, v in models.items()}
        gains = {a+'_'+b: log2(float(p[a]/p[b])) for a, b in CONTRASTS}
        groups[row['group']].append(gains)
        scored.append(dict(locus=row['locus'], probabilities={k: str(v) for k, v in p.items()}, gains=gains))
    bootstrap = base.reference_bootstrap if audit else base.bootstrap
    summaries = {}
    for a, b in CONTRASTS:
        key = a+'_'+b
        summaries[key] = bootstrap([dict(group=g, glyphs=len(rs), gain_bits=fsum(r[key] for r in rs))
                                    for g, rs in sorted(groups.items())], 1269000+index)
    result.update(scored=scored, contrasts=summaries)
    return {key: value['summary'] for key, value in summaries.items()}


def decision(summaries):
    def wins(a, b):
        forward = (a, b) in CONTRASTS
        key = a+'_'+b if forward else b+'_'+a
        return all((r['mean'] > .01 and r['low'] > 0) if forward else
                   (r['mean'] < -.01 and r['high'] < 0)
                   for r in (s[key] for s in summaries.values()))

    primary = next((a.upper()+'_OVER_MIX_RIVAL' for a, b in (('page', 'common'), ('common', 'page'))
                    if wins(a, b)), 'UNRESOLVED')
    joint = next((a.upper()+'_MIX_ADVANTAGE' for a in MODELS if all(wins(a, b) for b in MODELS if a != b)),
                 'UNRESOLVED')
    return joint, primary


def run(source, split, folds, audit, budget):
    prepared = {v: prepare(source['results'][v], split, folds, audit, budget) for v in base.VIEWS}
    results = {v: rs[0] for v, rs in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (v, rs) in enumerate(prepared.items()):
            summaries[v] = evaluate(*rs, audit, i)
    outcome, primary = decision(summaries) if summaries else ('UNASSESSABLE_MIX_SUPPORT', 'NOT_SCORED')
    return dict(outcome=outcome, primary=primary, results=results, summaries=summaries)


def receipt(result, audit, path, outputs, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'], primary=result['primary'],
                support={v: r['support'] for v, r in result['results'].items()}, summaries=result['summaries'],
                outputs=outputs, sources_consumed=[path], seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1269_registration.json')
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    closure = base.load('data/metadata/E1268_exposure_and_closure.json')
    assert closure['result'] == 'UNRESOLVED_AUDIT_PASS'
    allowed = reg['archives'][phase]
    assert allowed == closure[phase]['outputs'] and set(allowed) == {f'results/E1268/{phase}.json.gz'}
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

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        path, digest = next(iter(allowed.items()))
        consumed.append(path)
        source = json.loads(archive.read_once(path, digest))
        assert source['outcome'] == 'UNRESOLVED'
        base.near(source['summaries'], closure[phase]['summaries'])
        assert {v: r['support'] for v, r in source['results'].items()} == closure[phase]['support']
        result = run(source, split, folds, audit, budget)
        output_path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'same-page mixture')
        base.write(output_path, result, True)
        outputs[output_path] = base.sha(output_path)
        budget()
        assert (ROOT/output_path).stat().st_size <= 16*1024**2
        phase_receipt = receipt(result, audit, path, outputs, time.monotonic()-start)
        if audit:
            keys = ('outcome', 'primary', 'support', 'summaries')
            base.near({k: phase_receipt[k] for k in keys}, {k: producer[k] for k in keys}, 'receipt')
        base.write(f'{OUT}/{phase}_complete.json', phase_receipt)
        print(json.dumps(phase_receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
