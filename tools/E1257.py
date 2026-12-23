"""Compare attestation excess after standardizing exact opportunity counts."""

from collections import Counter, defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1255 as native
from src.statistics.q_prefix_conditioning import rational

base, opened = native.base, native.opened
OUT = 'results/E1257'
STUDIES = ('E1255', 'E1256')


def project(classes, historical):
    rows, seen = [], set()
    for record in classes:
        if record['status'] != 'VARIABLE':
            continue
        variants = record['variant_hashes'] if historical else [tuple(w) for w in record['variants']]
        m = len(variants)
        assert m > 1 and len(set(variants)) == m
        for row in record['occurrences']:
            identity = row['id'] if historical else (row['source_index'], row['position'], row['locus'])
            assert identity not in seen
            seen.add(identity)
            counts = record['off_fold_counts'][row['fold']]
            assert len(counts) == m and all(n >= 0 for n in counts)
            A = sum(n > 0 for n in counts)
            original = row['word_hash'] if historical else tuple(row['word'])
            observed = int(counts[variants.index(original)] > 0)
            scored = row['scored']
            assert observed == scored['observed']
            assert Fraction(scored['expected']) == Fraction(A, m)
            assert Fraction(scored['excess']) == observed-Fraction(A, m)
            rows.append(dict(identity=identity if historical else list(identity), group=row['group'],
                             opportunity=[m, A], observed=observed))
    return rows


def groups_by_opportunity(rows):
    strata = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for row in rows:
        key = tuple(row['opportunity'])
        values = strata[key][row['group']]
        values[0] += 1
        values[1] += row['observed']
    return strata


def match(historical, native):
    masses, counts = {}, []
    grouped = {'DIPL': groups_by_opportunity(historical), 'native': groups_by_opportunity(native)}
    sizes = {view: {key: sum(n for n, _ in groups.values()) for key, groups in strata.items()}
             for view, strata in grouped.items()}
    for key in sorted(sizes['DIPL'].keys() | sizes['native'].keys()):
        m, A = key
        a, b = (sizes[view].get(key, 0) for view in grouped)
        mass = min(a, b) if 0 < A < m else 0
        if mass:
            masses[key] = mass
        reason = 'MATCHED' if mass else 'INACTIVE' if A in (0, m) else 'UNMATCHED'
        counts.append(dict(opportunity=list(key), historical=a, native=b, mass=mass, disposition=reason))
    groups = {view: sorted({group for key in masses for group in strata[key]})
              for view, strata in grouped.items()}
    mass = sum(masses.values())
    support = dict(mass=mass, groups={view: len(names) for view, names in groups.items()},
                   informative={view: sum(n for (m, A), n in ns.items() if 0 < A < m)
                                for view, ns in sizes.items()},
                   passes=mass >= 20 and all(len(names) >= 8 for names in groups.values()))
    return dict(strata=counts, support=support), grouped, masses, groups


def rate(strata, masses):
    total = sum(masses.values())
    return sum(mass*Fraction(sum(h for _, h in strata[key].values()), sum(n for n, _ in strata[key].values()))
               for key, mass in masses.items())/total


def reweight(strata, groups, masses, weights, audit):
    totals = np.array([[strata[key].get(group, [0, 0])[0] for key in masses] for group in groups])
    hits = np.array([[strata[key].get(group, [0, 0])[1] for key in masses] for group in groups])
    if not audit:
        per_stratum = (weights @ hits)/(weights @ totals)
        return (per_stratum @ np.array(list(masses.values())))/sum(masses.values())
    draws = []
    for sample in weights:
        rates = [fsum(w*int(h) for w, h in zip(sample, hcol))/fsum(w*int(n) for w, n in zip(sample, ncol))
                 for hcol, ncol in zip(hits.T, totals.T)]
        draws.append(fsum(value*mass for value, mass in zip(rates, masses.values()))/sum(masses.values()))
    return np.array(draws)


def summarize(prepared, seed, audit):
    result, grouped, masses, groups = prepared
    assert result['support']['passes']
    expected = sum(mass*Fraction(A, m) for (m, A), mass in masses.items())/sum(masses.values())
    rates = {view: rate(strata, masses) for view, strata in grouped.items()}
    rng = np.random.Generator(np.random.PCG64(seed))
    draws = {}
    for view, strata in grouped.items():
        weights = rng.exponential(size=(2000, len(groups[view])))
        assert np.all(weights > 0)
        draws[view] = reweight(strata, groups[view], masses, weights, audit)
    difference = draws['DIPL']-draws['native']
    if audit:
        ordered = sorted(difference)
        def quantile(q):
            index = (len(ordered)-1)*q
            a = int(index)
            return ordered[a]+(index-a)*(ordered[a+1]-ordered[a])
        low, high = (float(quantile(q)) for q in (.025, .975))
    else:
        low, high = (float(x) for x in np.quantile(difference, [.025, .975]))
    delta = rates['DIPL']-rates['native']
    result.update(summary=dict(reference=rational(expected), rates={k: rational(v) for k, v in rates.items()},
                               excess={k: rational(v-expected) for k, v in rates.items()},
                               delta=rational(delta), low=low, high=high),
                  group_order=groups, draws=difference.tolist())
    return result['summary']


def run(audit, read, budget):
    history = read('E1256', None)
    assert history['outcome'] == 'HISTORICAL_FORM_GAIN'
    reference = project(history['scored']['dipl']['classes'], True)
    assert len(reference) == history['support']['selections']['BOTH']
    projections, prepared = {'DIPL': reference}, {}
    for view in base.VIEWS:
        budget()
        saved = read('E1255', view)
        rows = project(saved['classes'], False)
        assert len(rows) == saved['support']['words']
        projections[view] = rows
        prepared[view] = match(reference, rows)
    outcome, summaries = 'UNASSESSABLE_OPPORTUNITY_SUPPORT', {}
    if all(value[0]['support']['passes'] for value in prepared.values()):
        for i, (view, value) in enumerate(prepared.items()):
            budget()
            summaries[view] = summarize(value, 1257000+i, audit)
        outcome = 'UNRESOLVED'
        if all(row['delta']['decimal'] > .05 and row['low'] > 0 for row in summaries.values()):
            outcome = 'HISTORICAL_GAP_PERSISTS'
        if all(row['delta']['decimal'] < -.05 and row['high'] < 0 for row in summaries.values()):
            outcome = 'NATIVE_GAP_PERSISTS'
    return dict(outcome=outcome, summaries=summaries, projections=projections,
                comparisons={view: value[0] for view, value in prepared.items()})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1257_registration.json')
    assert not reg['sources'] and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['archives'][phase]
    original = {}
    for study, status in zip(STUDIES, ('UNRESOLVED_AUDIT_PASS', 'HISTORICAL_FORM_GAIN_AUDIT_PASS'), strict=True):
        closure = base.load(f'data/metadata/{study}_exposure_and_closure.json')
        assert closure['result'] == status and closure['remaining'] == 0
        original.update(closure[phase]['outputs'])
    assert allowed == original
    assert set(allowed) == {f'results/E1255/{phase}/{view}.json.gz' for view in base.VIEWS} | {f'results/E1256/{phase}.json.gz'}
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

    def read(study, view):
        path = f'results/{study}/{phase}/{view}.json.gz' if view else f'results/{study}/{phase}.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{study}_{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'attestation opportunity matching')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'], summaries=result['summaries'],
                       support={view: row['support'] for view, row in result['comparisons'].items()}, outputs=outputs, sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_attestation_opportunity import fixture
    inputs = fixture()
    reader = lambda study, view: inputs[study, view]
    produced = run(False, reader, lambda: None)
    audited = run(True, reader, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    assert produced['outcome'] == 'HISTORICAL_GAP_PERSISTS'
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
