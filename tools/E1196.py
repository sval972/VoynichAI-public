"""Decompose archived interior log gains by stable alphabet and context."""

import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1182 as base, E1194 as transport, E1195 as representation

OUT = 'results/E1196'
CLOSURE = 'data/metadata/E1193_exposure_and_closure.json'
LABELS = ('stable', 'other')


def attribution(counts, full, hybrid, stable, audit):
    assert counts.shape == full.shape == hybrid.shape == (len(stable),) * 3
    assert np.all(counts >= 0) and np.all(full > 0) and np.all(hybrid > 0)
    assert np.max(np.abs(full.sum(axis=2) - 1)) < 1e-12
    assert np.max(np.abs(hybrid.sum(axis=2) - 1)) < 1e-12
    context_stable = stable[:, None] & stable[None, :]
    masks = (stable, ~stable)
    total, count = {}, {}
    for c, row_type in enumerate((context_stable, ~context_stable)):
        for t, target_type in enumerate(masks):
            key = f'{LABELS[c]}_context_{LABELS[t]}_output'
            eligible = row_type[:, :, None] & target_type[None, None, :]
            count[key] = int(counts[eligible].sum())
            if audit:
                mass_terms, identity_terms = [], []
                for l, r in zip(*np.nonzero(row_type)):
                    pm = math.fsum(full[l, r, g] for g in np.flatnonzero(target_type))
                    qm = math.fsum(hybrid[l, r, g] for g in np.flatnonzero(target_type))
                    for g in np.flatnonzero(target_type & (counts[l, r] > 0)):
                        n = int(counts[l, r, g])
                        mass_terms.append(n * (math.log2(pm) - math.log2(qm)))
                        identity_terms.append(n * (math.log2(full[l, r, g] / pm) - math.log2(hybrid[l, r, g] / qm)))
                total[key] = dict(membership=math.fsum(mass_terms), identity=math.fsum(identity_terms))
            else:
                mass = np.log2(full[:, :, target_type].sum(axis=2) / hybrid[:, :, target_type].sum(axis=2))
                identity = np.log2(full / hybrid) - mass[:, :, None]
                total[key] = dict(membership=float(np.sum((counts * mass[:, :, None])[eligible])),
                                  identity=float(np.sum((counts * identity)[eligible])))
    direct = float(np.sum(counts * np.log2(full / hybrid)))
    assert abs(math.fsum(v for part in total.values() for v in part.values()) - direct) < 1e-9
    assert sum(count.values()) == int(counts.sum())
    return dict(counts=count, components=total, direct=direct)


def fold_report(packet, expected_events, audit):
    cubes = np.array([packet['folds'][str(i)]['visits'] for i in range(5)])
    full_counts = transport.recover(cubes, expected_events)
    stable = np.array([g in representation.SHARED for g in base.UNITS])
    result = []
    for fold, fit in enumerate(cubes):
        query = full_counts - fit
        original = [row for row in packet['line_scores'] if row['fold'] == fold]
        tables = np.array(packet['folds'][str(fold)]['tables'])
        hybrid, full = tables[1], tables[2]
        assert np.array_equal(hybrid[-1], full[-1]) and np.array_equal(hybrid[:, -1], full[:, -1])
        assert int(query.sum()) == sum(row['events'] for row in original)
        assert int(query[:-1, :-1].sum()) == sum(row['events_by_role'][0] for row in original)
        assert {r['group'] for r in original}.isdisjoint(packet['folds'][str(fold)]['groups'])
        report = attribution(query[:-1, :-1], full[:-1, :-1], hybrid[:-1, :-1], stable, audit)
        archived = math.fsum(row['glyph_logps'][2] - row['glyph_logps'][1] for row in original) / math.log(2)
        assert abs(report['direct'] - archived) < 2e-8
        result.append(dict(report, fold=fold, all_events=int(query.sum()), lines=len(original)))
    return result


def summarize(folds):
    direct = math.fsum(row['direct'] for row in folds)
    all_events = sum(row['all_events'] for row in folds)
    keys = tuple(folds[0]['components'])
    total = {k: {term: math.fsum(row['components'][k][term] for row in folds)
                 for term in ('membership', 'identity')} for k in keys}
    counts = {k: sum(row['counts'][k] for row in folds) for k in keys}
    assert abs(math.fsum(v for part in total.values() for v in part.values()) - direct) < 1e-9
    return dict(all_events=all_events, counts=counts, total_bits=total, direct=direct,
                rate=direct / all_events, stable_identity_fraction=total['stable_context_stable_output']['identity'] / direct)


def compare(current, previous):
    for a, b in zip(current['folds'], previous['folds'], strict=True):
        for field in ('fold', 'all_events', 'lines', 'counts'):
            assert a[field] == b[field]
        assert abs(a['direct'] - b['direct']) < 2e-8
        for key, part in a['components'].items():
            assert all(abs(value - b['components'][key][term]) < 2e-8 for term, value in part.items())
    base.near(current['summary'], previous['summary'], 'summary')


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1196_registration.json')
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest
    closure = base.load(CLOSURE)
    sources = reg['sources'][phase]
    assert sources == closure[phase]['outputs'] and reg['passes_per_view'] == 1
    assert reg['stable'] == list(representation.SHARED)
    if audit:
        production = base.load(f'{OUT}/producer_complete.json')
        for path, digest in production['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=sources, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs, summaries = [], {}, {}
    try:
        for view in base.VIEWS:
            path = f'results/E1193/{phase}/{view}.json.gz'
            consumed.append(path)
            packet = json.loads(transport.read_once(path, sources[path]))
            folds = fold_report(packet, transport.EXPECTED[view][0], audit)
            summary = summarize(folds)
            assert abs(summary['rate'] - closure[phase]['summaries'][view]['full_minus_hybrid']['pooled']) < 1e-12
            result = dict(folds=folds, summary=summary)
            output = f'{OUT}/{phase}/{view}.json.gz'
            if audit:
                compare(result, base.readgz(f'{OUT}/producer/{view}.json.gz'))
            base.write(output, result, True)
            outputs[output] = base.sha(output)
            summaries[view] = summary
            assert time.monotonic() - start < 600 and (ROOT / output).stat().st_size < 64 * 1024**2
        outcome = 'MAJORITY_OUTSIDE_RETAINED_TERM' if all(r['stable_identity_fraction'] < .5 for r in summaries.values()) else 'NOT_JOINT_MAJORITY'
        if audit:
            assert outcome == production['outcome']
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       seconds=time.monotonic() - start, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'outputs'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, sources_consumed=consumed, remaining_passes_retired=True,
                   outputs=outputs))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
