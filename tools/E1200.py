"""Paired historical control for the within-word position signature."""

from collections import Counter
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
from tools import E1182 as base, E1192 as address, E1198 as position
from tools.E267_control_spec import fold

OUT = 'results/E1200'
SOURCE = 'data/processed/E013/v1/aligned_records.jsonl.gz'
DIGEST = '3d3d6105a13b3292b78e3bbbcc7cbc29cf49b2fe352dd9365ed57cad0a8f1d8d'
FORMS = ('facs', 'dipl')
AGES = position.AGES
SIZE = 23
CONTRASTS = {'position_advantage': (2, 1), 'pooled_pair_advantage': (1, 0), 'position_pair_advantage': (3, 2)}
EXPECTED = {'accepted': 59158, 'excluded': 4068, 'marked_changed': 21275, 'unchanged': 37883}


def triplets(word, audit):
    if audit:
        return [(min(i + 1, 8), tuple(word[i - 2:i + 1])) for i in range(2, len(word))]
    return [(min(age, 8), cell) for age, cell in enumerate(zip(word, word[1:], word[2:]), 3)]


def aligned(row, audit):
    chunks = row['outside_chunks']
    spans = row['spans']
    assert len(chunks) == len(spans) + 1
    forms = [[text for i, chunk in enumerate(chunks) for text in
              ([chunk, spans[i][key]['text']] if i < len(spans) else [chunk])] for key in FORMS]
    assert all(''.join(parts) == row[key] for parts, key in zip(forms, FORMS))
    if audit:
        starts = [[sum(map(len, parts[:2 * i])) for i in range(len(chunks))] for parts in forms]
    else:
        starts = [[], []]
        offsets = [0, 0]
        for i, chunk in enumerate(chunks):
            for j, key in enumerate(FORMS):
                starts[j].append(offsets[j])
                offsets[j] += len(chunk) + (len(spans[i][key]['text']) if i < len(spans) else 0)
    return [(age_a, age_b, cell) for i, chunk in enumerate(chunks) for age, cell in triplets(chunk, audit)
            if (age_a := age + starts[0][i]) in AGES and (age_b := age + starts[1][i]) in AGES]


def project(lines, audit, budget):
    pages, decisions, statuses, seen = {}, [], Counter(), set()
    decoded = 0
    for raw in lines:
        decoded += len(raw)
        assert decoded <= 192 * 1024**2
        row = json.loads(raw)
        identity = row['record_id']
        assert identity not in seen
        seen.add(identity)
        key, status = row['page_event_path'], row['status']
        statuses[status] += 1
        decision = dict(record_id=identity, page=key, status=status, reason=row['reason'])
        if status == 'accepted':
            assert key and all(row[form] for form in FORMS)
            category = row['class']
            assert category in ('unchanged', 'marked_changed') and (row['facs'] == row['dipl']) == (category == 'unchanged')
            statuses[category] += 1
            decision['class'] = category
            decision['fold'] = fold(key)
            page = pages.setdefault(key, dict(fold=fold(key), pairs=Counter(), words=0,
                                    chars={form: Counter() for form in FORMS},
                                    events={form: Counter() for form in FORMS}))
            page['words'] += 1
            for form in FORMS:
                page['chars'][form].update(row[form])
                page['events'][form].update(triplets(row[form], audit))
            page['pairs'].update(aligned(row, audit))
        decisions.append(decision)
        if len(decisions) % 1000 == 0:
            budget()
    assert statuses == EXPECTED and len(pages) == 123
    return pages, decisions, decoded


def alphabet(fitting):
    frequency = Counter()
    for page in fitting:
        for form in FORMS:
            frequency.update(page['chars'][form])
    ranked = sorted(frequency, key=lambda glyph: (-frequency[glyph], glyph))
    return {glyph: i for i, glyph in enumerate(ranked[:SIZE - 1])}


def cube(pages, form, mapping):
    table = np.zeros((6, SIZE, SIZE, SIZE), dtype=int)
    for page in pages:
        for (age, cell), n in page['events'][form].items():
            table[(age - 3, *(mapping.get(glyph, SIZE - 1) for glyph in cell))] += n
    return table


def fit(table, audit):
    _, sep, full = address.probability_tables(table.sum(axis=0) + .5, audit)
    tables = []
    for age_counts in table[:len(AGES)]:
        age_sep, age_full = position.fit_position(age_counts, sep, audit)
        tables.append((sep, full, age_sep, age_full))
    return np.array(tables)


def page_score(page, form, mapping, model, audit):
    data = cube([page], form, mapping)[:len(AGES)]
    gains = {}
    for key, (hi, lo) in CONTRASTS.items():
        if audit:
            entries = [(a, l, r, c) for a, l, r, c in zip(*np.nonzero(data))]
            gains[key] = math.fsum(int(data[a, l, r, c]) * (math.log2(model[a, hi, l, r, c]) -
                                    math.log2(model[a, lo, l, r, c])) for a, l, r, c in entries)
        else:
            gains[key] = float(np.sum(data * np.log2(model[:, hi] / model[:, lo])))
    return dict(bits=gains, glyphs=sum(page['chars'][form].values()), targets=int(data.sum()),
                other=sum(n for g, n in page['chars'][form].items() if g not in mapping))


def paired_positions(page, mapping, models):
    result = {label: {'events': 0, 'bits': {form: 0. for form in FORMS}} for label in ('shifted', 'same')}
    for (a, b, cell), n in page['pairs'].items():
        entry = result['same' if a == b else 'shifted']
        entry['events'] += n
        i = tuple(mapping.get(g, SIZE - 1) for g in cell)
        for form, age in zip(FORMS, (a, b)):
            p = models[form]
            entry['bits'][form] += n * math.log2(p[(age - 3, 2, *i)] / p[(age - 3, 1, *i)])
    return result


def evaluate(pages, audit, budget):
    records, fits = [], {}
    for f in range(5):
        training = [page for page in pages.values() if page['fold'] != f]
        mapping = alphabet(training)
        cubes = {form: cube(training, form, mapping) for form in FORMS}
        fits[str(f)] = dict(alphabet=list(mapping), counts={form: matrix.tolist() for form, matrix in cubes.items()})
        models = {form: fit(matrix, audit) for form, matrix in cubes.items()}
        for key, page in sorted(pages.items()):
            if page['fold'] == f:
                result = {form: page_score(page, form, mapping, models[form], audit) for form in FORMS}
                records.append(dict(group=key, fold=f, words=page['words'], readings=result,
                                    aligned=paired_positions(page, mapping, models)))
        budget()
    sampler = base.reference_bootstrap if audit else base.bootstrap
    records.sort(key=lambda row: row['group'])
    effects = {}
    for key in CONTRASTS:
        effects[key] = {}
        for form in FORMS:
            groups = [dict(group=row['group'], gain_bits=row['readings'][form]['bits'][key],
                           glyphs=row['readings'][form]['glyphs']) for row in records]
            effects[key][form] = sampler(groups, 1200000)
        pairs = [dict(group=row['group'], glyphs=1, gain_bits=
                      row['readings']['facs']['bits'][key] / row['readings']['facs']['glyphs'] -
                      row['readings']['dipl']['bits'][key] / row['readings']['dipl']['glyphs']) for row in records]
        effects[key]['facs_minus_dipl'] = sampler(pairs, 1200000)
    aligned_totals = {}
    for label in ('shifted', 'same'):
        parts = [row['aligned'][label] for row in records]
        events = sum(p['events'] for p in parts)
        aligned_totals[label] = dict(events=events, pages=sum(p['events'] > 0 for p in parts),
                                     bits={form: math.fsum(p['bits'][form] for p in parts) for form in FORMS})
    return dict(records=records, fits=fits, effects=effects, aligned=aligned_totals)


def compare(result, old):
    assert result['fits'] == old['fits']
    base.near(result['effects'], old['effects'], 'bootstrap')
    for new, saved in zip(result['records'], old['records'], strict=True):
        assert all(new[k] == saved[k] for k in ('group', 'fold', 'words'))
        for form in FORMS:
            assert all(new['readings'][form][k] == saved['readings'][form][k] for k in ('glyphs', 'targets', 'other'))
            assert all(abs(value - saved['readings'][form]['bits'][key]) < 2e-8
                       for key, value in new['readings'][form]['bits'].items())
        base.near(new['aligned'], saved['aligned'], 'aligned_group')
    base.near(result['aligned'], old['aligned'], 'aligned_group')


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1200_registration.json')
    assert reg['source'] == SOURCE and reg['sha256'] == DIGEST and reg['passes_per_phase'] == 1
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/')) and base.sha(path) == digest
    if audit:
        old = base.load(f'{OUT}/producer_complete.json')
        assert old['sha256'] == base.sha(old['output']) and old['output'] == f'{OUT}/producer.json.gz'
    base.write(f'{OUT}/{phase}_started.json', dict(source=SOURCE, sha256=DIGEST, one_pass=True))
    start = time.monotonic()

    def budget():
        assert time.monotonic() - start < 600

    try:
        blob = (ROOT / SOURCE).read_bytes()
        assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == DIGEST
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            pages, decisions, decoded = project(stream, audit, budget)
        gates = []
        for f in range(5):
            query = [page for page in pages.values() if page['fold'] == f]
            gates.append(dict(fold=f, pages=len(query), targets={form: sum(n for p in query for (age, _), n in
                                                                          p['events'][form].items() if age in AGES)
                                                                for form in FORMS}))
        outcome = 'UNASSESSABLE_SUPPORT'
        scored, summaries = {}, {}
        if all(g['pages'] >= 10 and min(g['targets'].values()) >= 500 for g in gates):
            scored = evaluate(pages, audit, budget)
            summaries = {key: {form: model['summary'] for form, model in part.items()} for key, part in scored['effects'].items()}
            primary = summaries['position_advantage']['facs_minus_dipl']
            outcome = 'FAC_LARGER' if primary['mean'] > .005 and primary['low'] > 0 else 'UNRESOLVED'
            if primary['mean'] < -.005 and primary['high'] < 0:
                outcome = 'DIPL_LARGER'
        if audit:
            previous = base.readgz(old['output'])
            assert previous['decisions'] == decisions and previous['gates'] == gates and old['outcome'] == outcome
            if scored:
                compare(scored, previous['scored'])
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, dict(decisions=decisions, gates=gates, scored=scored), True)
        assert (ROOT / path).stat().st_size < 128 * 1024**2
        budget()
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, summaries=summaries,
                       aligned=scored.get('aligned'), gates=gates, decoded_bytes=decoded, seconds=time.monotonic() - start,
                       output=path, sha256=base.sha(path), source_consumed=SOURCE)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps({k: v for k, v in receipt.items() if k != 'gates'}, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic() - start, source_consumed=SOURCE, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
