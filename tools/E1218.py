"""Measure the word-end effect in two aligned historical readings."""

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
from tools import E1200 as historical, E1213 as edge
from tools.E1200 import address, base, position, SOURCE, DIGEST, FORMS, SIZE

OUT = 'results/E1218'
CONTRASTS = {'end_minus_start': (2, 1), 'end_minus_pooled': (2, 0), 'start_minus_pooled': (1, 0)}


def events(word, audit):
    if audit:
        indexed = ((i + 1, tuple(word[i - 2:i + 1])) for i in range(2, len(word)))
    else:
        indexed = enumerate(zip(word, word[1:], word[2:]), 3)
    for start, cell in indexed:
        end = len(word) + 1 - start
        yield (start, end, cell) if edge.matched.eligible(start, end) else (0, 0, cell)


def project(stream, audit, budget):
    pages, records, statuses, seen = {}, [], Counter(), set()
    decoded = 0
    for raw in stream:
        decoded += len(raw)
        assert decoded <= 192 * 1024**2
        row = json.loads(raw)
        identity, status, key = row['record_id'], row['status'], row['page_event_path']
        assert identity not in seen
        seen.add(identity)
        statuses[status] += 1
        record = dict(record_id=identity, page=key, status=status, reason=row['reason'])
        if status == 'accepted':
            category = row['class']
            assert key and all(row[form] for form in FORMS)
            assert category in ('unchanged', 'marked_changed') and (row['facs'] == row['dipl']) == (category == 'unchanged')
            statuses[category] += 1
            fold = historical.fold(key)
            record.update({'class': category, 'fold': fold})
            page = pages.setdefault(key, dict(fold=fold, words=0, chars={form: Counter() for form in FORMS},
                                              events={form: Counter() for form in FORMS}))
            page['words'] += 1
            for form in FORMS:
                page['chars'][form].update(row[form])
                page['events'][form].update(events(row[form], audit))
        records.append(record)
        if len(records) % 1000 == 0:
            budget()
    assert statuses == historical.EXPECTED and len(pages) == 123
    return pages, records, decoded


def target_count(page, form):
    return sum(n for (start, end, _), n in page['events'][form].items() if start != end)


def fit(fitting, form, mapping, audit):
    pooled = np.zeros((SIZE,) * 3, dtype=int)
    counts = np.zeros((2, 5, SIZE, SIZE, SIZE), dtype=int)
    source = (page['events'][form] for page in fitting)
    if audit:
        merged = Counter()
        for page in source:
            merged.update(page)
        source = [merged]
    for frequencies in source:
        for (start, end, cell), n in frequencies.items():
            i = tuple(mapping.get(glyph, SIZE - 1) for glyph in cell)
            pooled[i] += n
            if start:
                counts[(0, start - 3, *i)] += n
                counts[(1, end - 3, *i)] += n
    assert np.array_equal(counts[0].sum(axis=0), counts[1].sum(axis=0))
    prior = address.probability_tables(pooled + .5, audit)[1]
    tables = np.array([[position.fit_position(cube, prior, audit)[0] for cube in side] for side in counts])
    return prior, tables, pooled, counts


def score(page, form, mapping, model, audit):
    prior, tables, _, _ = model
    terms = {key: [] for key in CONTRASTS}
    shifted = 0
    for (start, end, cell), n in page['events'][form].items():
        if start == end:
            continue
        i = tuple(mapping.get(glyph, SIZE - 1) for glyph in cell)
        probs = prior[i], tables[(0, start - 3, *i)], tables[(1, end - 3, *i)]
        for key, (high, low) in CONTRASTS.items():
            p, q = probs[high], probs[low]
            terms[key].append(n * (math.log2(p) - math.log2(q) if audit else math.log2(p / q)))
        shifted += n
    assert shifted == target_count(page, form)
    return dict(glyphs=sum(page['chars'][form].values()), shifted=shifted,
                gains={key: math.fsum(values) for key, values in terms.items()})


def evaluate(pages, audit, budget):
    records, fits = [], {}
    for fold in range(5):
        fitting = [page for page in pages.values() if page['fold'] != fold]
        mapping = historical.alphabet(fitting)
        models = {form: fit(fitting, form, mapping, audit) for form in FORMS}
        fits[str(fold)] = dict(alphabet=list(mapping), counts={form: dict(pooled=value[2].tolist(),
                               clocks=value[3].tolist()) for form, value in models.items()})
        for group, page in sorted(pages.items()):
            if page['fold'] == fold:
                records.append(dict(group=group, fold=fold, words=page['words'],
                                    readings={form: score(page, form, mapping, models[form], audit) for form in FORMS}))
        budget()
    records.sort(key=lambda row: row['group'])
    sampler = base.reference_bootstrap if audit else base.bootstrap
    paired = [row for row in records if all(row['readings'][form]['shifted'] for form in FORMS)]
    effects = {}
    for key in CONTRASTS:
        effects[key] = {}
        for unit in ('shifted', 'glyphs'):
            cohort = paired if unit == 'shifted' else records
            entry = {}
            for form in FORMS:
                groups = [dict(group=row['group'], glyphs=row['readings'][form][unit],
                               gain_bits=row['readings'][form]['gains'][key]) for row in cohort]
                entry[form] = sampler(groups, 1218000)
            differences = [dict(group=row['group'], glyphs=1, gain_bits=
                                row['readings']['facs']['gains'][key] / row['readings']['facs'][unit] -
                                row['readings']['dipl']['gains'][key] / row['readings']['dipl'][unit])
                           for row in cohort]
            entry['facs_minus_dipl'] = sampler(differences, 1218000)
            effects[key][unit] = entry
    return dict(records=records, fits=fits, effects=effects, paired_pages=len(paired))


def decide(summary):
    contrast = summary['end_minus_start']['facs_minus_dipl']
    if contrast['mean'] > .005 and contrast['low'] > 0:
        return 'FAC_LARGER'
    if contrast['mean'] < -.005 and contrast['high'] < 0:
        return 'DIPL_LARGER'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1218_registration.json')
    assert reg['source'] == SOURCE and reg['sha256'] == DIGEST and reg['passes_per_phase'] == 1
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        previous = base.load(f'{OUT}/producer_complete.json')
        assert base.sha(f'{OUT}/producer.json.gz') == previous['sha256']
    base.write(f'{OUT}/{phase}_started.json', dict(source=SOURCE, sha256=DIGEST, one_pass=True))
    start = time.monotonic()

    def budget():
        assert time.monotonic() - start < 600

    try:
        blob = (ROOT / SOURCE).read_bytes()
        assert len(blob) <= 16 * 1024**2 and hashlib.sha256(blob).hexdigest() == DIGEST
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            pages, decisions, decoded = project(stream, audit, budget)
        gates = [{form: sum(target_count(page, form) for page in pages.values() if page['fold'] == fold)
                  for form in FORMS} for fold in range(5)]
        paired = sum(all(target_count(page, form) for form in FORMS) for page in pages.values())
        outcome, summary, signs = 'UNASSESSABLE_SUPPORT', {}, {}
        result = dict(decisions=decisions, gates=gates, paired_pages=paired)
        if paired >= 100 and all(count >= 500 for fold in gates for count in fold.values()):
            result.update(evaluate(pages, audit, budget))
            assert result['paired_pages'] == paired
            summary = {key: {name: row['summary'] for name, row in entry['shifted'].items()}
                       for key, entry in result['effects'].items()}
            signs = {form: all(summary[key][form]['mean'] > .005 and summary[key][form]['low'] > 0
                               for key in ('end_minus_start', 'end_minus_pooled')) for form in FORMS}
            outcome = decide(summary)
        result.update(outcome=outcome, directional=signs)
        if audit:
            base.near(result, base.readgz(f'{OUT}/producer.json.gz'), 'historical')
            assert previous['outcome'] == outcome
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        budget()
        assert (ROOT / path).stat().st_size < 128 * 1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, directional=signs,
                       seconds=time.monotonic() - start, source=SOURCE, sha256=base.sha(path), decoded=decoded,
                       gates=gates, paired_pages=paired, summary=summary)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), seconds=time.monotonic() - start, source=SOURCE, no_retry=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
