"""Compare fixed and multiple typed run realizations at a fixed scaffold."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1702 as flank

base, page, edits, aligned, encode = flank.base, flank.page, flank.edits, flank.aligned, flank.encode
SOURCE = flank.SOURCE
OUT = 'results/E1703'
REG = 'data/metadata/E1703_registration.json'
PROTOCOL = 'experiments/E1703_RUN_SCAFFOLD_REALIZATIONS_PROTOCOL.md'
CODE = 'tools/E1703.py'
MODELS = ('BASE', 'SINGLE', 'MULTIPLE')
PAIRS = (('MULTIPLE', 'SINGLE'), ('MULTIPLE', 'BASE'), ('SINGLE', 'BASE'))
PANELS = {'KNOWN': (200, 20), 'MULTICATEGORY': (50, 10), 'NOVEL': (50, 10), 'ANCHOR': (100, 15)}


def key_row(row, records):
    locus, i, _, _, _, _, start, n, cell, _, _ = row
    word = records[locus]['tokens'][i]
    key = sha256(encode([word[:start], word[start + n:], cell[-1]])).hexdigest()
    return key


def probabilities(prior, counts):
    total = sum(counts)
    if not total:
        return prior, prior, prior
    winners = [c == max(counts) for c in counts]
    modal = tuple(Fraction(w, sum(winners)) for w in winners)
    empirical = tuple(Fraction(c, total) for c in counts)
    blended = tuple(tuple((12 * p + total * q) / (total + 12) for p, q in zip(prior, target, strict=True))
                    for target in (modal, empirical))
    assert all(sum(p) == 1 and min(p) > 0 for p in blended)
    return prior, *blended


def oracle(rows, audit):
    result = {}
    for name, index in (('CORPUS', None), ('GROUP', 2), ('PAGE', 11), ('LINE', 0)):
        counts = defaultdict(Counter)
        locations = defaultdict(set)
        for row, key, _ in rows:
            cell = (key, None if index is None else row[index])
            counts[cell][row[7]] += 1
            locations[cell].add(row[2])
        paid, opportunities, conflicts = 0, 0, []
        for cell, hist in sorted(counts.items()):
            size = hist.total()
            if size > 1:
                opportunities += size
            gap = min(size - hist[n] for n in hist) if audit else size - max(hist.values())
            if gap:
                paid += gap
                conflicts.append(dict(cell=cell, groups=sorted(locations[cell]), paid=gap, exact=dict(sorted(hist.items()))))
        result[name] = dict(paid=paid, repeat_cell_events=opportunities, conflicting_cells=len(conflicts),
                            affected_groups=len({g for c in conflicts for g in c['groups']}), conflicts=conflicts)
    return result


def summarize(scored, limits, seed, audit):
    groups = defaultdict(list)
    for row, ps in scored:
        groups[row[2]].append((flank.category(row), ps))
    support = dict(runs=len(scored), groups=len(groups),
                   passes=len(scored) >= limits[0] and len(groups) >= limits[1])
    if not support['passes']:
        return dict(support=support)
    rows = []
    for g, values in sorted(groups.items()):
        n = len(values)
        ll = [fsum(log2(float(p[j][y])) for y, p in values) for j in range(3)]
        expected = [[fsum(float(p[j][y]) for _, p in values) / n for y in range(3)] for j in range(3)]
        observed = [sum(y == target for y, _ in values) / n for target in range(3)]
        rows.append(dict(group=g, n=n, bits=ll, expected=expected, observed=observed))
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for a, b in PAIRS:
        i, j = MODELS.index(a), MODELS.index(b)
        gain = [dict(group=r['group'], glyphs=r['n'], gain_bits=r['bits'][i] - r['bits'][j]) for r in rows]
        stats = boot(gain, seed)['summary']
        stats['negative_groups'] = sum(r['gain_bits'] < -1e-10 for r in gain)
        comparisons[a + '-' + b] = stats
    observed = [fsum(r['observed'][c] for r in rows) / len(rows) for c in range(3)]
    rates = {}
    for i, m in enumerate(MODELS):
        expected = [fsum(r['expected'][i][c] for r in rows) / len(rows) for c in range(3)]
        rates[m] = dict(expected=expected,
                        passes=abs(expected[1] - observed[1]) <= .05 and abs(expected[2] - observed[2]) <= .02)
    return dict(support=support, comparisons=comparisons, observed=observed, rates=rates, groups=rows)


def forecast(rows, records, folds, audit, seed, budget):
    modeled, panels = [], {name: [] for name in PANELS}
    for fold in sorted(set(folds.values())):
        budget()
        training = {}
        for row, key, _ in rows:
            if row[3] != fold:
                training.setdefault((row[2], key, flank.category(row)), row)
        counts = defaultdict(Counter)
        for _, key, category in training:
            counts[key][category] += 1
        baseline = flank.fit(list(training.values()), audit)
        words = {edits.word_hash(w) for r in records.values() if r['fold'] != fold for w in r['tokens'][1:]}
        assert not ({x[0] for x in training} & {r[2] for r, _, _ in rows if r[3] == fold})
        for row, key, anchor in rows:
            if row[3] != fold:
                continue
            pool = tuple(counts[key][c] for c in range(3))
            known, multiple, novel = sum(pool) > 0, sum(c > 0 for c in pool) > 1, row[4] not in words
            global_rates, tables = baseline
            prior = flank.smooth(tables[0], flank.row_key(row, 0), global_rates)
            ps = probabilities(prior, pool)
            for include, panel in zip((known, multiple, known and novel, known and anchor), PANELS, strict=True):
                if include:
                    panels[panel].append((row, ps))
            modeled.append([*row, key, anchor, novel, pool, [[str(q) for q in p] for p in ps]])
    return {name: summarize(p, PANELS[name], seed + j, audit)
            for j, (name, p) in enumerate(panels.items())}, modeled


def decision(views):
    if not all(v['panels'][k]['support']['passes'] for v in views.values() for k in ('KNOWN', 'MULTICATEGORY', 'ANCHOR')):
        return 'UNASSESSABLE_SCAFFOLD_SUPPORT'
    for model in ('MULTIPLE', 'SINGLE'):
        direction = 1 if model == 'MULTIPLE' else -1
        def passes(v):
            full = v['panels']['KNOWN']['comparisons']
            base_gain = full[model + '-BASE']
            pair = full['MULTIPLE-SINGLE']
            lower = pair['low'] if direction == 1 else -pair['high']
            return (direction * pair['mean'] > .05 and base_gain['mean'] > .05 and
                    min(lower, base_gain['low']) > 1e-10 and all(
                        direction * v['panels'][k]['comparisons']['MULTIPLE-SINGLE']['mean'] > 0
                        for k in ('MULTICATEGORY', 'ANCHOR')))
        if all(passes(v) for v in views.values()):
            return model + '_FORECAST_ADVANTAGE'
    return 'UNRESOLVED_SCAFFOLD_FORECAST'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    _, lineage = aligned.alignment(entries, audit, budget, owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT')
    anchors = [set(), set()]
    for line in lineage['receipts']:
        locus = line['locus']
        for i, j, x, y, _, _ in line['matched']:
            if x == y:
                assert entries[edits.VIEWS[0]][locus]['tokens'][i] == entries[edits.VIEWS[1]][locus]['tokens'][j]
                anchors[0].add((locus, i))
                anchors[1].add((locus, j))
    assert len(anchors[0]) == len(anchors[1]) and (owned or len(anchors[0]) == 4665)
    results = {s: {} for s in flank.prior.SIGNS}
    for i, view in enumerate(edits.VIEWS):
        records = entries[view]
        observations = flank.run_records(records, audit, budget)
        for j, sign in enumerate(results):
            rows = [(r + (records[r[0]]['page'],), key_row(r, records), r[:2] in anchors[i])
                    for r in observations if r[5] == sign]
            measurements, ledger = forecast(rows, records, folds, audit, 1703000 + 100*i + 10*j, budget)
            floors = {p: oracle([r for r in rows if r[2] or p == 'FULL'], audit) for p in ('FULL', 'ANCHOR')}
            p = floors['ANCHOR']['PAGE']
            floor_passes = (p['paid'] >= 20 and p['affected_groups'] >= 10 and
                            50 * p['paid'] >= p['repeat_cell_events'])
            results[sign][view] = dict(panels=measurements, ledger=ledger, floors=floors,
                                       floor_passes=floor_passes)
            checkpoint(dict(sign=sign, view=view, floor=p['paid'],
                            support={k: v['support'] for k, v in measurements.items()}))
    flags = {s: decision(v) for s, v in results.items()}
    return dict(outcome=flags['i'], decisions=flags, signs=results, anchors=len(anchors[0]),
                source_policy_counts=policy, alignment_lines=lineage['lines'])


def qualify():
    prior = (Fraction(1, 3),) * 3
    p = probabilities(prior, (5, 5, 0))
    assert p[1] == p[2] and probabilities(prior, (0, 0, 0)) == (prior,) * 3
    p = probabilities(prior, (7, 3, 0))
    assert p[1][0] > p[2][0] and p[2][1] > p[1][1]
    for lengths in product(range(1, 4), repeat=4):
        rows = [(('line', 1, 'group', 0, 'hash', 'i', 1, n, (), 'a', 'n', 'page'), 's', True)
                for n in lengths]
        exact = min(sum(n != k for n in lengths) for k in range(1, 4))
        assert all(r['paid'] == exact for r in oracle(rows, False).values())
        assert oracle(rows, True) == oracle(rows, False)
    assert len(aligned.edit.coverage.setup.layout_metadata()) == 2


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for row, split, folds in flank.prior.bound.fixture():
        words = list(row['tokens'])
        local_cycle = (row['source_line_start'] - 1) // 45
        words[1] = 'dain' if local_cycle % 2 else 'daiin'
        units = [['A' + codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i, end=i+1, code=c, rule_line=1) for i, c in enumerate(u)] for u in units]
        yield row | dict(tokens=words, units=units, spans=spans), split, folds


def run_once(path, digest, split, folds, out, audit, freeze, owned=False):
    phase = 'auditor' if audit else 'producer'
    start, peak, consumed = time.monotonic(), 0, []
    base.write(f'{out}/{phase}_started.json', dict(freeze=freeze, owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak, page.working_set())
        assert peak < 512*1024**2 and time.monotonic()-start < 180
    try:
        with (ROOT / out / f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell() < 4*1024**2
            base.write(f'{out}/{phase}_source_journal.json', dict(path=path, sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path, digest, True), split, folds, audit, budget, checkpoint, owned)
        budget()
        return page.finalize(result, audit, freeze, out, consumed, time.monotonic() - start, peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
                   consumed=consumed, remaining_passes_retired=True))
        raise


def owned():
    out = OUT + '/owned/' + str(time.time_ns())
    base.write(out + '/started.json', dict(native_payload_reads=0))
    qualify()
    path = out + '/invented.jsonl.gz'
    with gzip.open(ROOT / path, 'xb') as f:
        for row, split, folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, split, folds, out, audit, '0' * 40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    r = base.readgz(out + '/producer.json.gz')
    view = r['signs']['i']['ZL_EVA']
    assert r['alignment_lines'] == 682 and view['panels']['MULTICATEGORY']['support']['passes']
    assert view['floors']['FULL']['PAGE']['paid'] > 0
    base.write(out + '/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['81 exhaustive modal floors', 'equal ties and positive normalization',
                'native metadata loader', '682 invented lines, full forecasts and audited oracle']))
    print(out + '/qualification.json')


def main():
    if sys.argv[1:] == ['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source'] == SOURCE and all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status'] == 'PASS'
    assert len(freeze) == 40 and subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    split, folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())), split, folds, OUT, audit, freeze)))


if __name__ == '__main__':
    main()
