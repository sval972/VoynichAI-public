"""Calibrate the fixed-inventory line-order test on paired historical runs."""

from collections import Counter
import hashlib
import io
import json
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1200 as historical, E1264 as ordering
from tools.E1251 import RUNS, SOURCES

base, opened = ordering.base, ordering.opened
FORMS = historical.FORMS
OUT = 'results/E1265'


def paired_runs(alignment, runs, audit, budget, known_population):
    accepted, excluded, statuses = {}, [], Counter()
    identities = set()
    prior_start = -1
    for i, raw in enumerate(alignment):
        if i % 1000 == 0:
            budget()
        row = json.loads(raw)
        rid, start = row['record_id'], row['byte_start']
        assert rid not in identities and start > prior_start
        identities.add(rid)
        prior_start = start
        page, line = row['page_event_path'], row['line_event_path']
        status = row['status']
        statuses[status] += 1
        if status == 'excluded':
            assert row['reason']
            excluded.append(dict(id=rid, page=page, line=line, reason=row['reason']))
            continue
        assert status == 'accepted' and page and line
        marked = row['class'] == 'marked_changed'
        chunks, spans = row['outside_chunks'], row['spans']
        assert row['class'] in ('marked_changed', 'unchanged') and len(chunks) == len(spans)+1
        assert marked == bool(spans) == (row['facs'] != row['dipl'])
        words = {}
        for form in FORMS:
            changes = [span[form]['text'] for span in spans]
            assert all(changes)
            rebuilt = (chunks[0]+''.join(m+c for m, c in zip(changes, chunks[1:], strict=True)) if audit
                       else ''.join(c+m for c, m in zip(chunks, [*changes, ''], strict=True)))
            assert rebuilt and rebuilt == row[form]
            words[form] = tuple(rebuilt)
        statuses[row['class']] += 1
        accepted[rid] = page, line, i, words
    sequence = iter(accepted)
    projected, folds = [], {}
    for j, raw in enumerate(runs):
        if j % 1000 == 0:
            budget()
        run = json.loads(raw)
        ids = run['record_ids']
        page, line = run['page_event_path'], run['line_event_path']
        assert run['run_id'] == f'run{j}' and ids
        assert all(next(sequence, None) == rid for rid in ids)
        records = [accepted[rid] for rid in ids]
        assert all(r[:2] == (page, line) for r in records)
        assert all(b[2] == a[2]+1 for a, b in zip(records, records[1:]))
        if page not in folds:
            folds[page] = historical.fold(page)
        projected.append(dict(run=run['run_id'], page=page, line=line, group=page, fold=folds[page], ids=ids,
                              forms={form: tuple(r[3][form] for r in records) for form in FORMS}))
    assert next(sequence, None) is None and sum(len(r['ids']) for r in projected) == len(accepted)
    if known_population:
        assert statuses == historical.EXPECTED and len(projected) == 11347 and len(folds) == 123
    return projected, dict(excluded=excluded, statuses=dict(statuses), original_pages=len(folds))


def prepare(rows, audit, budget):
    tables = {form: ordering.training([dict(fold=r['fold'], words=r['forms'][form]) for r in rows], audit)
              for form in FORMS}
    by_form = {form: [] for form in FORMS}
    ledger, pages = [], set()
    varying_pages = {form: set() for form in FORMS}
    varying = Counter()
    for row in rows:
        budget()
        entry = {k: row[k] for k in ('run', 'page', 'line', 'group', 'fold', 'ids')}
        orders = {form: ordering.alternatives(words, audit) if len(words) >= 4 else (1, [])
                  for form, words in row['forms'].items()}
        common = all(len(forms) > 1 for _, forms in orders.values())
        status = {form: dict(candidates=size, disposition='OVER_CAP' if size > ordering.CAP
                             else 'MUTABLE' if size > 1 else 'SINGLETON')
                  for form, (size, _) in orders.items()}
        ledger.append(dict(entry, common=common, readings=status))
        if not common:
            continue
        pages.add(row['page'])
        for form, (size, forms) in orders.items():
            products = [ordering.pair_products(words, tables[form][row['fold']], audit) for words in forms]
            variable = any(len(set(values)) > 1 for values in zip(*products))
            if variable:
                varying[form] += 1
                varying_pages[form].add(row['page'])
            digest = hashlib.sha256(json.dumps([forms, [[str(a), str(b)] for a, b in products]],
                                              separators=(',', ':')).encode()).hexdigest()
            details = dict(entry, candidates=size, model_variation=variable, candidate_weight_sha256=digest,
                           observed_index=forms.index(row['forms'][form]))
            status[form]['model_variation'] = variable
            by_form[form].append((details, products))
    n = len(by_form[FORMS[0]])
    assert n == len(by_form[FORMS[1]]) == sum(r['common'] for r in ledger)
    support = dict(runs=len(ledger), common=n, common_pages=len(pages),
                   mutable={form: sum(r['readings'][form]['disposition'] == 'MUTABLE' for r in ledger)
                            for form in FORMS},
                   over_cap={form: sum(r['readings'][form]['disposition'] == 'OVER_CAP' for r in ledger)
                             for form in FORMS},
                   varying={form: varying[form] for form in FORMS},
                   varying_pages={form: len(v) for form, v in varying_pages.items()},
                   passes=n >= 30 and len(pages) >= 8 and all(varying[f] >= 15 and len(varying_pages[f]) >= 6
                                                            for f in FORMS))
    return dict(support=support, run_ledger=ledger), by_form


def run(alignment, runs, audit, budget, known_population=True):
    rows, provenance = paired_runs(alignment, runs, audit, budget, known_population)
    result, prepared = prepare(rows, audit, budget)
    result.update(provenance)
    summaries = {}
    outcome = 'UNASSESSABLE_HISTORICAL_LINE_ORDER'
    if result['support']['passes']:
        scores = {form: {} for form in FORMS}
        for form in FORMS:
            summaries[form] = ordering.evaluate(scores[form], prepared[form], audit, budget, 0)
        outcome = ordering.decision(summaries)
        if outcome != 'UNRESOLVED':
            outcome = 'HISTORICAL_'+outcome
        left, right = [scores[form]['contrasts']['directed_uniform'] for form in FORMS]
        assert left['indices'] == right['indices']
        paired = np.asarray(left['draws'])-np.asarray(right['draws'])
        if audit:
            ordered = sorted(paired)
            limits = []
            for q in (.025, .975):
                index = q*(len(ordered)-1)
                i = int(index)
                limits.append(float(ordered[i]+(index-i)*(ordered[i+1]-ordered[i])))
        else:
            limits = list(map(float, np.quantile(paired, [.025, .975])))
        point = left['summary']['mean']-right['summary']['mean']
        result.update(scored=scores, paired_draws=paired.tolist())
        summaries['facs_minus_dipl'] = dict(mean=point, low=limits[0], high=limits[1])
    return dict(result, outcome=outcome, summaries=summaries)


def receipt(result, audit, outputs, consumed, decoded, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                summaries=result['summaries'], support=result['support'], outputs=outputs,
                sources_consumed=consumed, decoded=decoded, seconds=seconds)


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1265_registration.json')
    assert reg['sources'] == SOURCES and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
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
        with read(historical.SOURCE, 'alignment') as alignment, read(RUNS, 'runs') as runs:
            result = run(alignment, runs, audit, budget)
        assert set(consumed) == set(SOURCES)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'historical run ordering')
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


def fixture_check():
    from tests.test_historical_line_order import fixture
    alignment, runs = fixture()
    produced = run(alignment, runs, False, lambda: None, False)
    audited = run(alignment, runs, True, lambda: None, False)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    p = receipt(produced, False, {'owned-producer': 'digest'}, ['owned'], {}, 0.)
    a = receipt(audited, True, {'owned-auditor': 'digest'}, ['owned'], {}, 0.)
    assert p['status'] == 'COMPLETE' and a['status'] == 'AUDIT_PASS'
    for key in ('outcome', 'support', 'summaries'):
        base.near(json.loads(json.dumps(p))[key], json.loads(json.dumps(a))[key], 'fixture receipt')
    assert p['outcome'] == 'HISTORICAL_DIRECTED_LINE_ORDER_GAIN'
    print('Invented producer, auditor, exact scores and real receipt JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
