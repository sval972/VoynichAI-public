"""Compare saved native and historical cut relocations at matched difficulty."""

from collections import Counter, defaultdict
import json
from math import floor, fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1278 as prior

base, archive = prior.base, prior.archive
OUT = 'results/E1281'
READINGS = ('native', 'facs', 'dipl')
SOURCES = ('E1278', 'E1280')


def margin_bin(value):
    close = round(value)
    return floor(close if abs(value-close) <= 1e-9 else value)


def project_score(scored, lengths, index, old_cut, new_cut, audit, historical):
    assert 0 < index < len(lengths)-2
    a, b = lengths[index:index+2]
    assert a != b
    before = sum(lengths[:index])
    assert (old_cut, new_cut) == (before+a, before+b)
    suffix = 'ratio' if historical else 'log_ratio'
    ratios = {m: scored[f'{m}_{suffix}'] for m in ('word', 'local')}
    for model, ratio in ratios.items():
        logs = scored[f'{model}_log2']
        if audit:
            assert abs(float(np.logaddexp2(*logs))) < 1e-9
            assert abs(logs[0]-logs[1]-ratio) < 1e-9
        else:
            base.near(list(prior.binary_score(ratio*prior.prior.LOG2)), logs, 'saved pair probability')
    residual = scored['word_log2'][0]-scored['local_log2'][0]
    assert abs(residual-scored['metrics']['word_local']) < 1e-9
    return (a, b, margin_bin(ratios['local'])), residual


def native_rows(saved, audit):
    source = saved['results']['paired']
    by_locus = {row['locus']: row for row in source['agreed_lines']}
    assert len(by_locus) == len(source['agreed_lines'])
    rows = []
    for line in source['scored']:
        original = by_locus[line['locus']]
        assert all(original[k] == line[k] for k in ('locus', 'page', 'group', 'fold'))
        geometry = [p for p in original['candidates'] if p['relocated'] is not None]
        values = []
        for pair, shape in zip(line['pairs'], geometry, strict=True):
            i = pair['pair_index']
            assert i == shape['pair_index']
            values.append(project_score(pair, original['lengths'], i, shape['recorded'],
                                        shape['relocated'], audit, False))
        rows.append((line['group'], values))
    assert sum(len(v) for _, v in rows) == source['support']['pairs']
    assert len(rows) == source['support']['lines'] and len({g for g, _ in rows}) == source['support']['groups']
    return rows


def historical_rows(source, audit, budget):
    by_run = {row['run']: row for row in source['run_ledger']}
    assert len(by_run) == len(source['run_ledger'])
    results = {f: [] for f in READINGS[1:]}
    for line in source['scored']:
        budget()
        original = by_run[line['run']]
        assert all(original[k] == line[k] for k in ('run', 'page', 'fold'))
        for f in READINGS[1:]:
            values = []
            for pair, i in zip(line['readings'][f], original['paired'], strict=True):
                assert pair['index'] == i
                values.append(project_score(pair, original['lengths'][f], i, pair['recorded'],
                                            pair['moved'], audit, True))
            results[f].append((line['page'], values))
    for rows in results.values():
        assert sum(len(v) for _, v in rows) == source['support']['pairs']
        assert len(rows) == source['support']['query_runs'] and len({g for g, _ in rows}) == source['support']['pages']
    return results


def aggregate(lines, audit):
    per_group = Counter(g for g, _ in lines)
    data = defaultdict(dict)
    if audit:
        buckets = defaultdict(list)
        for g, pairs in lines:
            mass = 1/(per_group[g]*len(pairs))
            for cell, score in pairs:
                buckets[cell, g].append((mass, mass*score))
        for (cell, g), values in buckets.items():
            weights, gains = zip(*values)
            data[cell][g] = len(values), fsum(weights), fsum(gains)
    else:
        for g, pairs in lines:
            mass = 1/(per_group[g]*len(pairs))
            for cell, score in pairs:
                n, weight, gain = data[cell].get(g, (0, 0., 0.))
                data[cell][g] = n+1, weight+mass, gain+mass*score
    assert abs(fsum(m for gs in data.values() for _, m, _ in gs.values())-len(per_group)) < 1e-9
    return data, sorted(per_group)


def select(data):
    cells = sorted(set().union(*(set(d) for d in data.values())))
    common, ledger = [], []
    for c in cells:
        groups = {r: len(data[r].get(c, {})) for r in READINGS}
        counts = {r: sum(n for n, _, _ in data[r].get(c, {}).values()) for r in READINGS}
        include = groups['native'] >= 3 and all(groups[r] >= 5 for r in READINGS[1:])
        ledger.append(dict(cell=list(c), groups=groups, counts=counts, included=include))
        if include:
            common.append(c)
    counts, groups, masses = {}, {}, {}
    for r, d in data.items():
        counts[r] = sum(n for c in common for n, _, _ in d[c].values())
        groups[r] = len({g for c in common for g in d[c]})
        masses[r] = fsum(m for c in common for _, m, _ in d[c].values())
    support = dict(cells=len(common), pairs=counts, groups=groups, restricted_mass=masses,
                   passes=len(common) >= 8 and counts['native'] >= 250 and groups['native'] >= 15
                   and all(groups[r] >= 20 for r in READINGS[1:]))
    return common, dict(support=support, cell_ledger=ledger)


def cell_matrix(data, cells, groups):
    index = {g: i for i, g in enumerate(groups)}
    counts, gains = np.zeros((len(cells), len(groups))), np.zeros((len(cells), len(groups)))
    for row, cell in enumerate(cells):
        for g, (_, weight, gain) in data[cell].items():
            counts[row, index[g]], gains[row, index[g]] = weight, gain
    return counts, gains


def project_draws(data, cells, groups, draws, audit):
    if audit:
        lookup = {g: i for i, g in enumerate(groups)}
        mass, gain = [], []
        for cell in cells:
            items = data[cell]
            order = sorted(items)
            weight, values = np.asarray([items[g][1:] for g in order]).T
            d = draws[:, [lookup[g] for g in order]]
            mass.append(np.einsum('ij,j->i', d, weight))
            gain.append(np.einsum('ij,j->i', d, values))
        return np.asarray(mass).T, np.asarray(gain).T
    mass, gain = cell_matrix(data, cells, groups)
    return draws @ mass.T, draws @ gain.T


def evaluate(result, data, groups, common, audit):
    rng = np.random.default_rng(1281000)
    assert groups['facs'] == groups['dipl']
    draws = {r: np.vstack((np.ones(len(groups[r])), rng.exponential(size=(2000, len(groups[r])))))
             for r in ('native', 'facs')}
    draws['dipl'] = draws['facs']
    projected = {r: project_draws(data[r], common, groups[r], draws[r], audit) for r in READINGS}
    mass, gain = projected['native']
    weights = mass/mass.sum(axis=1, keepdims=True)
    native = gain.sum(axis=1)/mass.sum(axis=1)
    summaries = {}
    estimates = {}
    for r in READINGS[1:]:
        m, g = projected[r]
        history = np.sum(weights*(g/m), axis=1)
        delta = history-native
        estimates[r] = delta[1:].tolist()
        low, high = np.quantile(delta[1:], [.025, .975])
        summaries[r] = dict(mean=float(delta[0]), low=float(low), high=float(high),
                            native=float(native[0]), standardized_history=float(history[0]),
                            unstandardized_matched_history=float(g[0].sum()/m[0].sum()))
    result.update(draws=estimates, native_cell_weights=weights[0].tolist(),
                  selected_cells=[list(c) for c in common])
    return summaries


def decide(summary):
    rows = list(summary.values())
    if all(r['mean'] > .05 and r['low'] > 0 for r in rows):
        return 'HISTORICAL_RESIDUAL'
    if all(r['mean'] < -.05 and r['high'] < 0 for r in rows):
        return 'NATIVE_RESIDUAL'
    if all(r['low'] >= -.05 and r['high'] <= .05 for r in rows):
        return 'SIMILAR_AT_MARGIN'
    return 'UNRESOLVED'


def run(native, history, audit, budget):
    projected = dict(native=native_rows(native, audit), **historical_rows(history, audit, budget))
    data, groups = {}, {}
    for r, rows in projected.items():
        data[r], groups[r] = aggregate(rows, audit)
    common, result = select(data)
    totals = {r: sum(len(v) for _, v in rows) for r, rows in projected.items()}
    result['unmatched_pairs'] = {r: totals[r]-result['support']['pairs'][r] for r in READINGS}
    summaries = {}
    if result['support']['passes']:
        expected = dict(native=native['summaries']['word_local']['mean'],
                        **{r: history['summaries'][r]['word_local']['mean'] for r in READINGS[1:]})
        for r, values in data.items():
            baseline = fsum(g for gs in values.values() for _, _, g in gs.values())/len(groups[r])
            assert abs(baseline-expected[r]) < 1e-9
        result['unrestricted_means'] = expected
        summaries = evaluate(result, data, groups, common, audit)
    outcome = decide(summaries) if summaries else 'UNASSESSABLE_RELOCATION_OVERLAP'
    return dict(outcome=outcome, results={'matched': result}, summaries=summaries)


def receipt(result, audit, outputs, consumed, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                support=result['results']['matched']['support'], summaries=result['summaries'],
                outputs=outputs, sources_consumed=consumed, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1281_registration.json')
    assert reg['passes_per_file'] == dict(producer=1, auditor=1) and not reg['sources']
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    closures = {study: base.load(f'data/metadata/{study}_exposure_and_closure.json') for study in SOURCES}
    paths = {f'results/{study}/{phase}.json.gz' for study in SOURCES}
    allowed = reg['archives'][phase]
    expected = {p: digest for closure in closures.values() for p, digest in closure[phase]['outputs'].items()}
    assert set(allowed) == paths and allowed == expected
    if preflight_only:
        print(f'{phase}: all frozen metadata bindings and input paths qualified')
        return
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE' and producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(study):
        path = f'results/{study}/{phase}.json.gz'
        assert path in allowed and path not in consumed
        consumed.append(path)
        payload = json.loads(archive.read_once(path, allowed[path]))
        old = closures[study][phase]
        assert payload['outcome'] == old['outcome']
        base.near(payload['summaries'], old['summaries'], 'archived closure summaries')
        return payload

    try:
        native, history = [read(study) for study in SOURCES]
        result = run(native, history, audit, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'matched relocation difficulty')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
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
