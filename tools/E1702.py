"""Compare equally informed left and right flank models for typed run length."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from math import fsum, log2
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1700 as prior, E1621 as duration

base, page, edits, aligned, encode = prior.base, prior.page, prior.edits, prior.aligned, prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1702'
REG = 'data/metadata/E1702_registration.json'
PROTOCOL = 'experiments/E1702_RUN_FLANK_DIRECTION_PROTOCOL.md'
CODE = 'tools/E1702.py'
MODELS = ('BASE', 'LEFT', 'RIGHT')
PAIRS = (('RIGHT', 'LEFT'), ('RIGHT', 'BASE'), ('LEFT', 'BASE'))


def run_records(records, audit, budget):
    observations = []
    for locus, record in sorted(records.items()):
        budget()
        words = record['tokens']
        for index, word in enumerate(words[1:], 1):
            if not re.fullmatch('[a-z]+', word):
                continue
            for sign, start, n in duration.word_runs(word, audit):
                stop = start + n
                if start == 0 or stop == len(word):
                    continue
                cell = (min(start, 3), min(len(word) - stop, 3), index == len(words) - 1)
                observations.append((locus, index, record['group'], record['fold'], edits.word_hash(word),
                                     sign, start, n, cell, word[start - 1], word[stop]))
    return observations


def category(row):
    return min(3, row[7]) - 1


def fit(rows, audit):
    pools = Counter(category(row) for row in rows)
    if audit:
        tables = tuple(Counter((row_key(row, i), category(row)) for row in rows)
                       for i in range(3))
    else:
        tables = (Counter(), Counter(), Counter())
        for row in rows:
            target = category(row)
            for i, table in enumerate(tables):
                table[row_key(row, i), target] += 1
    global_rates = tuple(Fraction(pools[i] + 1, len(rows) + 3) for i in range(3))
    return global_rates, tables


def row_key(row, model):
    return (row[8],) if model == 0 else (row[8], row[8 + model])


def smooth(table, key, parent):
    counts = tuple(table[key, i] for i in range(3))
    out = tuple((n + 12 * p) / (sum(counts) + 12) for n, p in zip(counts, parent, strict=True))
    assert sum(out) == 1 and min(out) > 0
    return out


def predict(model, row):
    global_rates, tables = model
    baseline = smooth(tables[0], row_key(row, 0), global_rates)
    return (baseline, *(smooth(tables[i], row_key(row, i), baseline) for i in (1, 2)))


def summarize(scored, panel, seed, audit):
    groups = defaultdict(list)
    for row, predictions in scored:
        groups[row[2]].append((category(row), predictions))
    counts = Counter(category(row) for row, _ in scored)
    support = dict(runs=len(scored), groups=len(groups), classes=[counts[i] for i in range(3)])
    n, g, k = (100, 15, 15) if panel == 'NOVEL' else (200, 20, 25)
    support['passes'] = len(scored) >= n and len(groups) >= g and min(counts[0], counts[1]) >= k
    if not support['passes']:
        return dict(support=support)
    rows = []
    for group, records in sorted(groups.items()):
        size = len(records)
        totals = [fsum(log2(float(ps[i][target])) for target, ps in records) for i in range(3)]
        predicted = [[fsum(float(ps[i][c]) for _, ps in records) / size for c in range(3)] for i in range(3)]
        actual = [sum(target == c for target, _ in records) / size for c in range(3)]
        rows.append(dict(group=group, n=size, bits=totals, expected=predicted, observed=actual))
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for a, b in PAIRS:
        i, j = MODELS.index(a), MODELS.index(b)
        gain = [dict(group=r['group'], glyphs=r['n'], gain_bits=r['bits'][i] - r['bits'][j]) for r in rows]
        summary = boot(gain, seed)['summary']
        summary['negative_groups'] = sum(r['gain_bits'] < -1e-10 for r in gain)
        comparisons[a + '-' + b] = summary
    actual = [fsum(r['observed'][c] for r in rows) / len(rows) for c in range(3)]
    rates = {}
    for i, m in enumerate(MODELS):
        expected = [fsum(r['expected'][i][c] for r in rows) / len(rows) for c in range(3)]
        rates[m] = dict(expected=expected, passes=abs(expected[1] - actual[1]) <= .05 and
                        abs(expected[2] - actual[2]) <= .02)
    return dict(support=support, comparisons=comparisons, observed=actual, rates=rates, groups=rows)


def decision(views):
    full = [panels['FULL'] for panels in views.values()]
    anchored = [panels['ANCHORED'] for panels in views.values()]
    novel = [panels['NOVEL'] for panels in views.values() if panels['NOVEL']['support']['passes']]
    if not all(panel['support']['passes'] for panel in full + anchored):
        return 'UNASSESSABLE_SUPPORT'
    for direction in ('RIGHT', 'LEFT'):
        sign = 1 if direction == 'RIGHT' else -1
        def check(panel, gate):
            c = panel['comparisons']
            relative, baseline = c['RIGHT-LEFT'], c[direction + '-BASE']
            tail = relative['low'] if sign == 1 else -relative['high']
            return (sign * relative['mean'] > gate and baseline['mean'] > gate and
                    (gate == 0 or min(tail, baseline['low']) > 1e-10))
        if all(check(p, .05) for p in full) and all(check(p, 0) for p in anchored + novel):
            return direction + '_FORECAST_ADVANTAGE'
    return 'UNRESOLVED_DIRECTION'


def evaluate(raw, split, folds, audit, budget, checkpoint, owned):
    entries, policy = edits.parse_records(raw, split, folds, audit, budget, owned)
    _, lineage = aligned.alignment(entries, audit, budget, owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT', alignment=lineage)
    anchors = [set(), set()]
    for line in lineage['receipts']:
        for i, j, a, b, _, _ in line['matched']:
            if a == b:
                locus = line['locus']
                assert entries[edits.VIEWS[0]][locus]['tokens'][i] == entries[edits.VIEWS[1]][locus]['tokens'][j]
                anchors[0].add((locus, i))
                anchors[1].add((locus, j))
    assert len(anchors[0]) == len(anchors[1]) and (owned or len(anchors[0]) == 4665)
    results = {s: {} for s in prior.SIGNS}
    for v, view in enumerate(edits.VIEWS):
        records = entries[view]
        rows = run_records(records, audit, budget)
        for j, sign in enumerate(prior.SIGNS):
            observations = [r for r in rows if r[5] == sign]
            by_fold = {}
            for fold in sorted(set(folds.values())):
                budget()
                fitting = [r for r in observations if r[3] != fold]
                stock = {edits.word_hash(w) for r in records.values() if r['fold'] != fold for w in r['tokens'][1:]}
                model = fit(fitting, audit)
                assert not ({r[2] for r in fitting} & {r[2] for r in observations if r[3] == fold})
                by_fold[fold] = model, stock
            panels = {k: [] for k in ('FULL', 'ANCHORED', 'NOVEL')}
            ledger = []
            for r in observations:
                model, stock = by_fold[r[3]]
                prediction = predict(model, r)
                anchored, novel = r[:2] in anchors[v], r[4] not in stock
                entry = (r, prediction)
                panels['FULL'].append(entry)
                if anchored:
                    panels['ANCHORED'].append(entry)
                if novel:
                    panels['NOVEL'].append(entry)
                ledger.append([*r, anchored, novel, [[str(q) for q in p] for p in prediction]])
            measures = {name: summarize(p, name, 1702000 + 100*v + 10*j + k, audit)
                        for k, (name, p) in enumerate(panels.items())}
            results[sign][view] = measures
            measures['ledger'] = ledger
            checkpoint(dict(view=view, sign=sign, panels={k: measures[k]['support'] for k in panels}))
    flags = {s: decision(r) for s, r in results.items()}
    return dict(outcome=flags['i'], decisions=flags, signs=results, source_policy_counts=policy,
                anchors=len(anchors[0]), alignment_lines=lineage['lines'])


def qualify():
    observations = []
    for index in range(60):
        n = index % 2 + 1
        observations.append(('L', index, 'G', 0, 'W', 'i', 1, n, (1, 1, False), 'a', 'r' if n == 2 else 's'))
    a, b = fit(observations, False), fit(observations, True)
    reflected = fit([r[:-2] + (r[-1], r[-2]) for r in observations], True)
    for r in observations:
        p = predict(a, r)
        mirror = predict(reflected, r[:-2] + (r[-1], r[-2]))
        assert p == predict(b, r) and p == (mirror[0], mirror[2], mirror[1])
        target = category(r)
        assert p[2][target] > max(p[0][target], p[1][target])
    empty = predict(fit([], True), observations[0])
    assert empty == ((Fraction(1, 3),) * 3,) * 3
    assert len(aligned.edit.coverage.setup.layout_metadata()) == 2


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
        for row, split, folds in prior.bound.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False, True):
        receipt = run_once(path, digest, split, folds, out, audit, '0' * 40, True)
    assert receipt['status'] == 'AUDIT_PASS'
    result = base.readgz(out + '/producer.json.gz')
    assert result['alignment_lines'] == 682 and result['signs']['i']['ZL_EVA']['FULL']['support']['passes']
    base.write(out + '/qualification.json', dict(status='PASS', native_payload_reads=0, complete=receipt,
        checks=['one-sided synthetic forecast and reflection', 'exact positive probabilities',
                'actual layout loader', '682 invented common lines and audited forecasts']))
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
