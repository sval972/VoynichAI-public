"""Calibrate past-page spelling gains on paired historical readings."""

from collections import Counter, defaultdict
import hashlib
import io
import json
from math import fsum
from pathlib import Path
import sys
import time

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1193 as interior, E1280 as control, E1286 as mass, E1291 as gain

historical, base, opened = control.historical, control.base, control.opened
FORMS, RUNS, SOURCES = control.FORMS, control.RUNS, control.SOURCES
OUT = 'results/E1292'
CAP = base.AGE_CAP


def rank(record_id):
    return hashlib.sha256(str(record_id).encode()).digest(), record_id


def alphabets(admitted):
    counts = {fold: Counter() for fold in range(5)}
    for row in admitted:
        for words in row['forms'].values():
            counts[row['fold']].update(g for word in words for g in word)
    total = sum(counts.values(), Counter())
    result = {}
    for fold in range(5):
        fitting = total-counts[fold]
        glyphs = sorted(fitting, key=lambda g: (-fitting[g], g))[:22]
        result[fold] = {g: i for i, g in enumerate(glyphs)}
    return result


def prepare(rows, budget):
    line_ranks, admitted, skipped = defaultdict(dict), [], []
    for row in rows:
        budget()
        page, line = row['page'], row['line']
        ranks = line_ranks[page]
        line_rank = ranks.setdefault(line, len(ranks))
        assert line_rank == len(ranks)-1
        if any(len(word) > CAP for form in FORMS for word in row['forms'][form]):
            skipped.append(row['run'])
        else:
            admitted.append(dict(row, line_rank=line_rank))
    mappings = alphabets(admitted)
    records = defaultdict(list)
    counts = Counter()
    for row in admitted:
        budget()
        mapping = mappings[row['fold']]
        forms = zip(*(row['forms'][f] for f in FORMS), strict=True)
        for ident, words in zip(row['ids'], forms, strict=True):
            lengths = tuple(map(len, words))
            if min(lengths) >= 3 and all(g in mapping for word in words for g in word):
                records[row['page'], lengths].append((rank(ident), row['line_rank'], ident, words))
    for donors in records.values():
        donors.sort()
    queries = defaultdict(list)
    for row in admitted:
        budget()
        mapping = mappings[row['fold']]
        forms = list(zip(*(row['forms'][f] for f in FORMS), strict=True))
        for i, target in enumerate(forms[1:], 1):
            lengths = tuple(map(len, target))
            context = tuple(word[-1] for word in forms[i-1])
            if min(lengths) < 3:
                counts['TOO_SHORT'] += 1
                continue
            if not all(g in mapping for word in target for g in word) or not all(g in mapping for g in context):
                counts['UNREPRESENTED'] += 1
                continue
            older = [(ident, words) for _, line, ident, words in records[row['page'], lengths]
                     if line < row['line_rank']-1][:48]
            if not older:
                counts['NO_OLDER_DONOR'] += 1
                continue
            counts['ELIGIBLE'] += 1
            entry = {k: row[k] for k in ('page', 'line', 'run', 'fold', 'line_rank')}
            entry.update(id=row['ids'][i], donor_ids=[ident for ident, _ in older], lengths=list(lengths))
            queries[row['page']].append((entry, target, context, [words for _, words in older]))
    selected = [q for page in sorted(queries) for q in sorted(queries[page], key=lambda q: rank(q[0]['id']))[:16]]
    requests, hits, hit_pages = set(), Counter(), defaultdict(set)
    for entry, target, context, donors in selected:
        budget()
        for i, form in enumerate(FORMS):
            distances = set()
            for words in donors:
                d = words[i]
                requests.add((entry['fold'], form, context[i], d))
                distances.add(sum(a != b for a, b in zip(target[i], d, strict=True)))
            for name, present in (('exact', 0 in distances), ('variant', bool({1, 2} & distances))):
                if present:
                    hits[form, name] += 1
                    hit_pages[form, name].add(entry['page'])
    matches = {f: {n: dict(targets=hits[f, n], pages=len(hit_pages[f, n])) for n in ('exact', 'variant')} for f in FORMS}
    support = dict(runs=len(rows), admitted=len(admitted), candidates=counts['ELIGIBLE'], selected=len(selected),
                   pages=len(queries), queries=len(requests), matches=matches, dispositions=dict(counts),
                   passes=len(selected) >= 300 and len(queries) >= 25 and len(requests) <= 90000
                   and all(r['targets'] >= 20 and r['pages'] >= 8 for m in matches.values() for r in m.values()))
    return dict(support=support, long_runs=skipped, selected=[q[0] for q in selected]), admitted, mappings, selected


def fit(rows, form, mapping, audit, budget):
    other, space = len(mapping), len(mapping)+1
    ages = mass.spaces.position.AGES
    shape = (space+1, space+1, space)
    visits = np.zeros(shape, dtype=int)
    stops = np.zeros_like(visits)
    age_counts = {age: np.zeros((space,)*3, dtype=int) for age in ages}
    for row in rows:
        budget()
        words = [tuple(mapping.get(g, other) for g in word) for word in row['forms'][form]]
        for cell, age, stop in base.events(words, audit):
            idx = tuple(space if g == base.SPACE else g for g in cell)
            visits[idx] += 1
            stops[idx] += stop
            if age in age_counts:
                age_counts[age][idx] += 1
    frequencies = visits + .5
    frequencies[space, space] = 0.
    full = mass.address.normalize(frequencies)
    hybrid = interior.hybrid_table(visits, full, audit)
    aged = {a: mass.spaces.position.fit_position(c, hybrid[:-1, :-1], audit)[0] for a, c in age_counts.items()}
    return hybrid, full, aged, (stops+.5)/(visits+1)


def evaluate(result, admitted, mappings, queries, audit, budget):
    scored, groups = [], defaultdict(list)
    recurrence = mass.backward if audit else mass.forward
    for fold, mapping in mappings.items():
        local = [q for q in queries if q[0]['fold'] == fold]
        if not local:
            continue
        fitting = [row for row in admitted if row['fold'] != fold]
        assert not {row['page'] for row in fitting} & {q[0]['page'] for q in local}
        models = {f: fit(fitting, f, mapping, audit, budget) for f in FORMS}
        kernels, cache = {}, {}
        for entry, target, context, donors in local:
            budget()
            reading = {}
            for i, form in enumerate(FORMS):
                key = form, len(target[i])
                if key not in kernels:
                    kernels[key] = tuple(mass.factors(models[form], key[1], CAP))
                context_id = mapping[context[i]]

                def probability(donor):
                    dkey = form, context_id, donor
                    if dkey not in cache:
                        ids = tuple(mapping[g] for g in donor)
                        p = recurrence(ids, context_id, kernels[key])
                        assert all(x > 0 for x in p) and fsum(p) <= 1 + 1e-12
                        cache[dkey] = float(p[0]), fsum(p[1:])
                    return cache[dkey]

                reading[form] = gain.laws(target[i], [d[i] for d in donors], probability, audit)
            groups[entry['page']].append(reading)
            scored.append(dict(entry, readings=reading))
    result.update(scored=scored, alphabets={str(f): list(m) for f, m in mappings.items()})
    sampler = base.reference_bootstrap if audit else base.bootstrap
    effects = {}
    for form in FORMS:
        effects[form] = {}
        for a, b in gain.CONTRASTS:
            data = [dict(group=page, glyphs=len(rs),
                         gain_bits=fsum(r[form]['scores'][a]-r[form]['scores'][b] for r in rs))
                    for page, rs in sorted(groups.items())]
            effects[form][a+'_'+b] = sampler(data, 1292000)
    result['effects'] = effects
    return {form: {k: v['summary'] for k, v in values.items()} for form, values in effects.items()}


def run(alignment, runs, audit, budget, known_population=True):
    rows, provenance = historical.paired_runs(alignment, runs, audit, budget, known_population)
    result, admitted, mappings, queries = prepare(rows, budget)
    summaries = evaluate(result, admitted, mappings, queries, audit, budget) if result['support']['passes'] else {}
    outcome = gain.decide(summaries)
    outcome = {'VARIANTS_ADD': 'HISTORICAL_VARIANTS_ADD', 'VARIANTS_HURT': 'HISTORICAL_VARIANTS_HURT',
               'WITHIN_REPEAT_MARGIN': 'WITHIN_HISTORICAL_MARGIN',
               'UNASSESSABLE_REPEAT_VARIANT_SUPPORT': 'UNASSESSABLE_HISTORICAL_VARIANTS'}.get(outcome, outcome)
    return dict(result, **provenance, outcome=outcome, summaries=summaries)


def receipt(result, audit, outputs, consumed, decoded, seconds):
    return dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                summaries=result['summaries'], support=result['support'], outputs=outputs,
                sources_consumed=consumed, decoded=decoded, seconds=seconds)


def main(audit, preflight_only=False):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1292_registration.json')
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
            base.near(result, base.readgz(producer_path), 'historical earlier-page variant gain')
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
