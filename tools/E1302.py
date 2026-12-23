"""Test conditional intermediate gains in paired known-writing readings."""

from collections import Counter, defaultdict
import io
import json
from math import comb, fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1292 as control, E1300 as bridge

base, historical, opened = control.base, control.historical, control.opened
FORMS, RUNS, SOURCES = control.FORMS, control.RUNS, control.SOURCES
mass = bridge.mass
OUT = 'results/E1302'


def prepare(queries, mappings, form_index, budget):
    pairs, pages = [], set()
    counts, mutable_pages, work = Counter(), defaultdict(set), {}
    targets = 0
    for entry, spellings, contexts, donors in queries:
        budget()
        fold, page = entry['fold'], entry['page']
        mapping = mappings[fold]
        v = len(mapping)+1
        context = mapping[contexts[form_index]]
        target = tuple(mapping[g] for g in spellings[form_index])
        words = sorted({tuple(mapping[g] for g in donor[form_index]) for donor in donors})
        n = len(target)
        shell = comb(n, 2)*(v-1)**2
        count = 0
        for donor in words:
            changed = bridge.changes(donor, target)
            if len(changed) != 2:
                continue
            count += 1
            available = bridge.anchors(donor, words)
            key = fold, context, donor, available
            if key not in work:
                work[key] = bridge.candidate_count(available, v)
            alternatives = work[key]
            observed = any(target[i] in available[i] for i in changed)
            assert 0 <= alternatives <= shell
            if 0 < alternatives < shell:
                counts[observed] += 1
                mutable_pages[observed].add(page)
            else:
                assert observed == (alternatives == shell)
            pages.add(page)
            ident = {k: entry[k] for k in ('page', 'line', 'id', 'run', 'fold')}
            row = dict(ident, context=context, target=list(target), donor=list(donor),
                       bridge=observed, shell=shell, bridge_alternatives=alternatives)
            pairs.append((row, key))
        targets += bool(count)
    candidates = sum(work.values())
    factors = sum(len(key[2])*count for key, count in work.items())
    support = dict(targets=targets, pairs=len(pairs), pages=len(pages), jobs=len(work),
                   mutable_bridged=counts[True], mutable_unbridged=counts[False],
                   bridged_pages=len(mutable_pages[True]), unbridged_pages=len(mutable_pages[False]),
                   candidates=candidates, factors=factors,
                   passes=len(pairs) >= 100 and len(pages) >= 15
                   and all(counts[k] >= 20 and len(mutable_pages[k]) >= 8 for k in (True, False))
                   and candidates <= 2000000 and factors <= 20000000)
    return dict(support=support, eligible=[r for r, _ in pairs]), pairs


def evaluate(result, pairs, admitted, mappings, form, audit, index, budget):
    groups, scored = defaultdict(list), []
    for fold, mapping in mappings.items():
        active = [(row, key) for row, key in pairs if key[0] == fold]
        if not active:
            continue
        fitting = [row for row in admitted if row['fold'] != fold]
        assert not {row['page'] for row in fitting} & {row['page'] for row, _ in active}
        model = control.fit(fitting, form, mapping, audit, budget)
        kernels, scales, cache = {}, {}, {}
        for row, key in active:
            budget()
            _, context, donor, available = key
            n = len(donor)
            if n not in kernels:
                kernels[n] = tuple(mass.factors(model, n, control.CAP))
            weights = kernels[n]
            skey = n, context
            if skey not in scales:
                scales[skey] = bridge.length.length_scales(weights, context, audit)
            if key not in cache:
                cache[key] = bridge.bridge_probability(donor, available, context, weights, scales[skey], audit)
            p = cache[key]
            gains = bridge.scores(row['bridge'], p)
            groups[row['page']].append(gains)
            scored.append(dict(row, expected=p, gains=gains))
    sampler = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a, b in bridge.CONTRASTS:
        values = [dict(group=g, glyphs=len(rs), gain_bits=fsum(r[a]-r[b] for r in rs))
                  for g, rs in sorted(groups.items())]
        contrasts[a+'_'+b] = dict(groups=values, bootstrap=sampler(values, 1302000+index))
    result.update(scored=scored, contrasts=contrasts, observed_bridges=sum(r['bridge'] for r in scored),
                  expected_bridges=fsum(r['expected'] for r in scored))
    return {k: row['bootstrap']['summary'] for k, row in contrasts.items()}


def run(alignment, runs, audit, budget):
    rows, provenance = historical.paired_runs(alignment, runs, audit, budget, True)
    old, admitted, mappings, queries = control.prepare(rows, budget)
    phase = 'auditor' if audit else 'producer'
    expected = base.load('data/metadata/E1292_exposure_and_closure.json')[phase]['support']
    assert old['support'] == expected
    prepared = {f: prepare(queries, mappings, i, budget) for i, f in enumerate(FORMS)}
    results = {form: r[0] for form, r in prepared.items()}
    summaries = {}
    if all(r['support']['passes'] for r in results.values()):
        for i, (form, row) in enumerate(prepared.items()):
            summaries[form] = evaluate(*row, admitted, mappings, form, audit, i, budget)
    decision = bridge.decide(summaries) if summaries else 'UNASSESSABLE_HISTORICAL_INTERMEDIATE_SUPPORT'
    return dict(outcome=decision, summaries=summaries, results=results, old_support=old['support'],
                support={form: r['support'] for form, r in results.items()}, **provenance)


def receipt(result, audit, outputs, consumed, decoded, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                summaries=result['summaries'], support=result['support'], outputs=outputs,
                sources_consumed=consumed, decoded=decoded, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1302_registration.json')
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
            base.near(result, base.readgz(producer_path), 'known-writing attested intermediate')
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
