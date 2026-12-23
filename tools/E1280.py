"""Historical control for the fixed-count one-cut relocation benchmark."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
import io
import json
from math import fsum, log, log1p, prod
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.boundary_masks import gap_context
from tools import E1265 as historical, E1278 as native

base, opened = historical.base, historical.opened
FORMS, RUNS, SOURCES = historical.FORMS, historical.RUNS, historical.SOURCES
OUT = 'results/E1280'
UNK = '<UNK>'
CAP = base.AGE_CAP
METRICS = ('word_local', 'word_accuracy', 'local_accuracy')


def prepare(rows, budget):
    admitted, ledger, query = [], [], []
    for row in rows:
        budget()
        entry = {k: row[k] for k in ('run', 'page', 'line', 'group', 'fold', 'ids')}
        lengths = {f: list(map(len, row['forms'][f])) for f in FORMS}
        entry['lengths'] = lengths
        n = len(row['ids'])
        assert all(len(ls) == n for ls in lengths.values())
        if n < 3 or any(max(ls) > CAP for ls in lengths.values()):
            entry.update(status='TOO_SHORT' if n < 3 else 'WORD_OVER_CAP', paired=[], single_view=[])
            ledger.append(entry)
            continue
        admitted.append(row)
        paired, single = [], []
        for i in range(1, n-2):
            movable = [f for f in FORMS if lengths[f][i] != lengths[f][i+1]]
            if len(movable) == len(FORMS):
                paired.append(i)
            elif movable:
                single.append([i, movable[0]])
        entry.update(status='PAIRED' if paired else 'NO_COMMON_MOVE', paired=paired, single_view=single)
        ledger.append(entry)
        if paired:
            query.append((row, entry))
    n_pairs = sum(len(r['paired']) for _, r in query)
    pages = len({r['page'] for r, _ in query})
    fits = [sum(r['fold'] != fold for r in admitted) for fold in range(5)]
    support = dict(runs=len(rows), admitted=len(admitted), query_runs=len(query), pairs=n_pairs, pages=pages,
                   fit_counts=fits, one_reading_pairs=sum(len(r['single_view']) for r in ledger),
                   passes=n_pairs >= 150 and len(query) >= 100 and pages >= 15 and min(fits) >= 100)
    return dict(support=support, run_ledger=ledger), admitted, query


def fit_word(words, audit):
    alphabet = {g for run in words for word in run for g in word} | {UNK}
    visits, stops = Counter(), Counter()
    for run in words:
        for cell, _, stop in base.events(run, audit):
            visits[cell] += 1
            if stop:
                stops[cell] += 1
    totals = Counter()
    for cell, count in visits.items():
        totals[cell[:2]] += count
    return alphabet, visits, stops, totals


def two_word_log(prev, words, model, audit):
    alphabet, visits, stops, totals = model
    v = len(alphabet)
    events = base.events(((prev,), *words), audit)
    if audit:
        def factor(cell, age, stop):
            glyph = Fraction(2*visits[cell]+1, 2*totals[cell[:2]]+v)
            rate = Fraction(2*stops[cell]+1, 2*visits[cell]+2) if age < CAP else Fraction(1)
            return glyph*(rate if stop else 1-rate)
        result = prod(factor(c, a, s) for c, a, s in events)
        return log(result.numerator)-log(result.denominator)
    terms = []
    for cell, age, stop in events:
        glyph = (visits[cell]+.5)/(totals[cell[:2]]+.5*v)
        rate = (stops[cell]+.5)/(visits[cell]+1) if age < CAP else 1.
        terms.append(log(glyph)+ (log(rate) if stop else log1p(-rate)))
    return fsum(terms)


def fit_gap(words, audit):
    if not audit:
        model = native.local.GraphicGaps(words)
        return model.probability
    snapshot = native.local.gap_audit.gap_counts(words)
    pair, quad = ({tuple(row['context']): row['counts'] for row in snapshot[k]} for k in ('pairs', 'quads'))
    counts = snapshot['total']
    overall = Fraction(2*counts.get('1', 0)+1, 2*sum(counts.values())+2)

    @cache
    def probability(context):
        p = overall
        for counts in (pair.get(context[1:3], {}), quad.get(context, {})):
            n = sum(counts.values())
            p = Fraction(counts.get('1', 0), n+20)+Fraction(20, n+20)*p
        return p

    return probability


def score(words, i, model, gap, audit):
    lengths = list(map(len, words))
    start = sum(lengths[:i])
    a, b = lengths[i:i+2]
    assert a != b and 0 < i < len(words)-2
    recorded, moved = start+a, start+b
    stream = tuple(g if g in model[0] else UNK for word in words for g in word)
    first, last = stream[start:recorded], stream[recorded:start+a+b]
    alternative = (stream[start:moved], stream[moved:start+a+b])
    assert tuple(map(len, alternative)) == (b, a) and first+last == sum(alternative, ())
    prev = stream[start-1]
    word = two_word_log(prev, (first, last), model, audit)-two_word_log(prev, alternative, model, audit)
    context = native.local.gap_audit.context if audit else gap_context
    probs = [float(gap(context(stream, pos))) for pos in (recorded, moved)]
    local = fsum((log(probs[0]), -log1p(-probs[0]), -log(probs[1]), log1p(-probs[1])))
    word_logs, local_logs = native.binary_score(word), native.binary_score(local)
    metrics = dict(word_local=word_logs[0]-local_logs[0], word_accuracy=int(word/native.prior.LOG2 > 1e-10),
                   local_accuracy=int(local/native.prior.LOG2 > 1e-10))
    return dict(index=i, recorded=recorded, moved=moved, word_log2=list(word_logs), local_log2=list(local_logs),
                word_ratio=word/native.prior.LOG2, local_ratio=local/native.prior.LOG2, metrics=metrics)


def evaluate(result, admitted, queries, audit, budget):
    values = {f: defaultdict(list) for f in FORMS}
    scored, fits = [], []
    decisions = {f: {m: Counter() for m in ('word', 'local')} for f in FORMS}
    for fold in range(5):
        fitting = [r for r in admitted if r['fold'] != fold]
        groups = {r['page'] for r in fitting}
        models = {}
        for f in FORMS:
            words = [r['forms'][f] for r in fitting]
            models[f] = fit_word(words, audit), fit_gap(words, audit)
            budget()
        fits.append(dict(fold=fold, runs=len(fitting), pages=sorted(groups),
                         alphabet_size={f: len(models[f][0][0]) for f in FORMS}))
        for row, entry in queries:
            if row['fold'] != fold:
                continue
            assert row['page'] not in groups
            candidates = {}
            for f in FORMS:
                word, gap = models[f]
                pairs = [score(row['forms'][f], i, word, gap, audit) for i in entry['paired']]
                candidates[f] = pairs
                values[f][row['page']].append({k: fsum(p['metrics'][k] for p in pairs)/len(pairs) for k in METRICS})
                for m, counter in decisions[f].items():
                    for p in pairs:
                        ratio = p[m+'_ratio']
                        key = 'agreed' if ratio > 1e-10 else 'moved' if ratio < -1e-10 else 'tied'
                        counter[key] += 1
            scored.append(dict(run=row['run'], page=row['page'], fold=fold, readings=candidates))
            budget()
    assert len(scored) == result['support']['query_runs']
    sampler = base.reference_bootstrap if audit else base.bootstrap
    all_contrasts = {}
    for f, groups in values.items():
        all_contrasts[f] = {}
        for k in METRICS:
            data = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[k] for r in rs)) for g, rs in sorted(groups.items())]
            all_contrasts[f][k] = sampler(data, 1280000)
    paired = [all_contrasts[f]['word_local'] for f in FORMS]
    assert paired[0]['indices'] == paired[1]['indices']
    draws = [a-b for a, b in zip(*(p['draws'] for p in paired), strict=True)]
    summary = {f: {k: v['summary'] for k, v in d.items()} for f, d in all_contrasts.items()}
    summary['facs_minus_dipl'] = dict(mean=paired[0]['summary']['mean']-paired[1]['summary']['mean'],
                                     low=float(np.quantile(draws, .025)), high=float(np.quantile(draws, .975)))
    word = [summary[f]['word_local'] for f in FORMS]
    diagnostic = ('WORD_RELOCATION_GAIN' if all(s['mean'] > .02 and s['low'] > 0 for s in word) else
                  'LOCAL_RELOCATION_GAIN' if all(s['mean'] < -.02 and s['high'] < 0 for s in word) else 'UNRESOLVED')
    result.update(scored=scored, fits=fits, contrasts=all_contrasts, decisions=decisions, diagnostic=diagnostic)
    return summary


def decide(summary):
    accuracy = [summary[f][m+'_accuracy'] for f in FORMS for m in ('word', 'local')]
    if all(r['mean'] >= .98 and r['low'] > .95 for r in accuracy):
        return 'NEAR_CEILING'
    if any(r['high'] < .98 for r in accuracy):
        return 'HISTORICAL_SHORTFALL'
    return 'UNRESOLVED'


def run(alignment, runs, audit, budget, known_population=True):
    rows, provenance = historical.paired_runs(alignment, runs, audit, budget, known_population)
    result, admitted, queries = prepare(rows, budget)
    result.update(provenance)
    summary = evaluate(result, admitted, queries, audit, budget) if result['support']['passes'] else {}
    outcome = decide(summary) if summary else 'UNASSESSABLE_HISTORICAL_RELOCATION'
    return dict(result, outcome=outcome, summaries=summary)


def receipt(result, audit, outputs, consumed, decoded, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                summaries=result['summaries'], support=result['support'], outputs=outputs,
                sources_consumed=consumed, decoded=decoded, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1280_registration.json')
    assert reg['sources'] == SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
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
    base.write(f'{OUT}/{phase}_started.json', dict(sources=SOURCES, one_pass_each=True))
    start = time.monotonic()
    consumed, decoded, outputs = [], {}, {}

    def budget():
        assert time.monotonic()-start < 300

    def read(path, key):
        assert path in SOURCES and path not in consumed
        base.write(f'{OUT}/{phase}_{key}_started.json', dict(path=path, digest=SOURCES[path]))
        consumed.append(path)
        payload = opened.archive.read_once(path, SOURCES[path], cap=192*1024**2)
        decoded[key] = len(payload)
        return io.BytesIO(payload)

    try:
        with read(historical.historical.SOURCE, 'alignment') as alignment, read(RUNS, 'runs') as runs:
            result = run(alignment, runs, audit, budget)
        assert set(consumed) == set(SOURCES)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'historical cut relocation')
            assert result['outcome'] == producer['outcome']
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        phase_receipt = receipt(result, audit, outputs, consumed, decoded, time.monotonic()-start)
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
