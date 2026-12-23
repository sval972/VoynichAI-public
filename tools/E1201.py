"""Match the historical position-fit budgets to the larger native view."""

from bisect import bisect_left
from collections import defaultdict
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as archive, E1200 as historical

OUT = 'results/E1201'
DRAWS = 3
PRIMARY = 'position_advantage'


def budgets(age_archive, interior_archive):
    result = []
    for f in range(5):
        fit = age_archive['fits'][str(f)]
        other = interior_archive['folds'][str(f)]
        assert fit['groups'] == other['groups']
        exact = np.asarray(fit['counts'])
        interior = np.asarray(other['visits'])[:-1, :-1]
        assert exact.shape == (5, *interior.shape)
        late = interior - exact.sum(axis=0)
        assert np.all(exact >= 0) and np.all(late >= 0)
        result.append([int(cube.sum()) for cube in exact] + [int(late.sum())])
    return result


def sample(cube, budget, seed, audit):
    flat = cube.ravel()
    cumulative = np.cumsum(flat)
    total = int(cumulative[-1])
    assert 0 <= budget <= total and np.all(flat >= 0)
    selected = np.sort(np.random.Generator(np.random.PCG64(seed)).choice(total, size=budget, replace=False))
    if audit:
        values = selected.tolist()
        boundaries = [0, *(bisect_left(values, int(end)) for end in cumulative)]
        drawn = np.diff(boundaries)
    else:
        bins = np.searchsorted(cumulative, selected, side='right')
        drawn = np.bincount(bins, minlength=len(flat))
    assert drawn.sum() == budget and np.all(drawn <= flat)
    digest = hashlib.sha256(selected.astype('<i8', copy=False).tobytes()).hexdigest()
    return drawn.reshape(cube.shape), digest


def summarize(records, audit):
    results = {}
    sampler = base.reference_bootstrap if audit else base.bootstrap
    for key in historical.CONTRASTS:
        results[key] = {}
        for form in historical.FORMS:
            effects = [dict(group=r['group'], glyphs=r['readings'][form][0]['glyphs'],
                            gain_bits=math.fsum(d['bits'][key] for d in r['readings'][form]) / DRAWS) for r in records]
            draws = [math.fsum(r['readings'][form][d]['bits'][key] / r['readings'][form][d]['glyphs']
                               for r in records) / len(records) for d in range(DRAWS)]
            results[key][form] = dict(fit_means=draws, bootstrap=sampler(effects, 1201000))
        pairs = []
        for r in records:
            left, right = (r['readings'][form] for form in historical.FORMS)
            differences = [a['bits'][key] / a['glyphs'] - b['bits'][key] / b['glyphs'] for a, b in zip(left, right)]
            pairs.append(dict(group=r['group'], glyphs=1, gain_bits=math.fsum(differences) / DRAWS))
        results[key]['facs_minus_dipl'] = dict(bootstrap=sampler(pairs, 1201000))
    return results


def decision(primary):
    forms = [primary[form] for form in historical.FORMS]
    if all(max(r['fit_means']) < -.005 and r['bootstrap']['summary']['high'] < 0 for r in forms):
        return 'DEFICIT_PERSISTS'
    if all(min(r['fit_means']) > .005 and r['bootstrap']['summary']['low'] > 0 for r in forms):
        return 'REVERSAL'
    return 'MIXED'


def verify_original(pages, original, audit, budget):
    by_group = {r['group']: r for r in original['records']}
    assert set(pages) == set(by_group)
    prepared = []
    for f in range(5):
        fitting = [page for page in pages.values() if page['fold'] != f]
        mapping = historical.alphabet(fitting)
        assert list(mapping) == original['fits'][str(f)]['alphabet']
        full = {form: historical.cube(fitting, form, mapping) for form in historical.FORMS}
        assert all(cube.tolist() == original['fits'][str(f)]['counts'][form] for form, cube in full.items())
        query = {g: p for g, p in pages.items() if p['fold'] == f}
        models = {form: historical.fit(cube, audit) for form, cube in full.items()}
        for g, page in query.items():
            assert page['words'] == by_group[g]['words'] and f == by_group[g]['fold']
            for form in historical.FORMS:
                current = historical.page_score(page, form, mapping, models[form], audit)
                saved = by_group[g]['readings'][form]
                assert all(current[k] == saved[k] for k in ('glyphs', 'targets', 'other'))
                assert all(abs(current['bits'][k] - v) < 2e-8 for k, v in saved['bits'].items())
        prepared.append((mapping, full, query))
        budget()
    return prepared


def evaluate(prepared, sizes, audit, budget):
    scores = defaultdict(lambda: {form: [] for form in historical.FORMS})
    allocations = []
    for f, (mapping, fit_cubes, query) in enumerate(prepared):
        for d in range(DRAWS):
            for r, form in enumerate(historical.FORMS):
                slices, hashes = [], []
                for a, (old, size) in enumerate(zip(fit_cubes[form], sizes[f])):
                    cube, digest = sample(old, size, 1201000 + 1000 * d + 100 * f + 10 * r + a, audit)
                    slices.append(cube)
                    hashes.append(digest)
                allocations.append(dict(fold=f, draw=d, form=form, hashes=hashes,
                                        retained=[int(c.sum()) for c in slices], counts=np.array(slices).tolist()))
                model = historical.fit(np.array(slices), audit)
                for g, page in query.items():
                    scores[g][form].append(historical.page_score(page, form, mapping, model, audit))
                budget()
    records = [dict(group=g, readings=rs) for g, rs in sorted(scores.items())]
    return dict(records=records, allocations=allocations, effects=summarize(records, audit))


def compare(result, previous):
    assert result['allocations'] == previous['allocations']
    for a, b in zip(result['records'], previous['records'], strict=True):
        assert a['group'] == b['group']
        for form in historical.FORMS:
            for new, old in zip(a['readings'][form], b['readings'][form], strict=True):
                assert all(new[k] == old[k] for k in ('glyphs', 'targets', 'other'))
                assert all(abs(new['bits'][k] - v) < 2e-8 for k, v in old['bits'].items())
    base.near(result['effects'], previous['effects'], 'bootstrap')


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1201_registration.json')
    assert reg['historical_source'] == historical.SOURCE and reg['historical_sha256'] == historical.DIGEST
    assert reg['passes_per_file_per_phase'] == 1 and reg['draws'] == DRAWS
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    expected = reg['numeric_sources'][phase]
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        assert old['output'] == f'{OUT}/producer.json.gz' and base.sha(old['output']) == old['sha256']
    base.write(f'{OUT}/{phase}_started.json', dict(historical_source=historical.SOURCE, numeric_sources=expected, one_pass_each=True))
    start = time.monotonic()
    consumed = []

    def budget():
        assert time.monotonic() - start < 600

    def read(path):
        assert path in expected and path not in consumed
        consumed.append(path)
        return json.loads(archive.read_once(path, expected[path], cap=192*1024**2))

    try:
        native_ages = read(f'results/E1198/{phase}/IT_EVA.json.gz')
        native_interior = read(f'results/E1193/{phase}/IT_EVA.json.gz')
        sizes = budgets(native_ages, native_interior)
        original = read(f'results/E1200/{phase}.json.gz')
        assert len(consumed) == len(expected) == 3
        consumed.append(historical.SOURCE)
        blob = (ROOT / historical.SOURCE).read_bytes()
        assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == historical.DIGEST
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            pages, decisions, decoded = historical.project(stream, audit, budget)
        assert original['decisions'] == decisions
        prepared = verify_original(pages, original['scored'], audit, budget)
        readiness = [dict(fold=f, budget=size, available={form: table.sum(axis=(1,2,3)).tolist()
                                                          for form, table in fit.items()})
                     for f, ((_, fit, _), size) in enumerate(zip(prepared, sizes))]
        ready = all(all(s <= n for s, n in zip(row['budget'], ns)) for row in readiness for ns in row['available'].values())
        outcome = 'UNASSESSABLE_BUDGET'
        result, summaries = {}, {}
        if ready:
            result = evaluate(prepared, sizes, audit, budget)
            outcome = decision(result['effects'][PRIMARY])
            summaries = {k: {form: dict(summary=entry['bootstrap']['summary'], means=entry.get('fit_means'))
                              for form, entry in part.items()} for k, part in result['effects'].items()}
        if audit:
            old_data = base.readgz(old['output'])
            assert readiness == old_data['readiness'] and old['outcome'] == outcome
            if ready:
                compare(result, old_data['result'])
        output = f'{OUT}/{phase}.json.gz'
        base.write(output, dict(readiness=readiness, result=result), True)
        assert (ROOT / output).stat().st_size < 128 * 1024**2
        budget()
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       readiness=readiness, sources_consumed=consumed, decoded_historical_bytes=decoded,
                       seconds=time.monotonic() - start, output=output, sha256=base.sha(output))
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'readiness'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
