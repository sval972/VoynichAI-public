"""Test the fixed historical alphabet collapse on E1241's exact pairs."""

from collections import Counter, defaultdict
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1241 as exchange

base, historical, FORMS = exchange.base, exchange.historical, exchange.FORMS
OUT = 'results/E1242'
METRICS = ('exact', 'collapsed', 'attenuation')


def fold_vocabulary(occurrences, fold, audit):
    train = [row for row in occurrences if row['fold'] != fold]
    if audit:
        per_page = defaultdict(lambda: dict(chars={form: Counter() for form in FORMS}))
        for row in train:
            for form, word in zip(FORMS, row['words'], strict=True):
                per_page[row['page']]['chars'][form].update(word)
        mapping = historical.alphabet(per_page.values())
    else:
        frequencies = Counter(glyph for row in train for word in row['words'] for glyph in word)
        ranked = sorted(frequencies, key=lambda glyph: (-frequencies[glyph], glyph))
        mapping = {glyph: i for i, glyph in enumerate(ranked[:historical.SIZE-1])}
    exact = [Counter(row['words'][i] for row in train) for i in range(len(FORMS))]
    collapsed = [Counter(mapped(row['words'][i], mapping) for row in train) for i in range(len(FORMS))]
    return mapping, exact, collapsed


def mapped(word, mapping):
    return tuple(mapping.get(glyph, historical.SIZE-1) for glyph in word)


def attestation(counts):
    return sum(n > 0 for n in counts[:2])-sum(n > 0 for n in counts[2:])


def evaluate(occurrences, prepared, archived, audit, budget):
    frozen_pairs = {tuple(row['ids']): row['counts'] for row in archived['records']}
    dictionaries = [fold_vocabulary(occurrences, fold, audit) for fold in range(5)]
    by_page, records = defaultdict(list), []
    for design, orbit in prepared:
        if not all(design['mutable']):
            continue
        identity = tuple(design['ids'])
        mapping, exact_vocabs, coarse_vocabs = dictionaries[design['fold']]
        readings = {}
        for i, (form, words) in enumerate(zip(FORMS, orbit, strict=True)):
            projected = [mapped(word, mapping) for word in words]
            exact = [exact_vocabs[i][word] for word in words]
            coarse = [coarse_vocabs[i][word] for word in projected]
            assert exact == frozen_pairs[identity][i]
            assert all(a <= b for a, b in zip(exact, coarse, strict=True))
            before, after = attestation(exact), attestation(coarse)
            readings[form] = dict(exact=before, collapsed=after, attenuation=before-after,
                                  counts=coarse, inert=projected[:2] == projected[2:],
                                  query_other=sum(glyph not in mapping for word in words[:2] for glyph in word),
                                  query_units=sum(map(len, words[:2])))
        record = dict(ids=design['ids'], readings=readings)
        records.append(record)
        by_page[design['page']].append(record)
        budget()
    assert len(records) == len(frozen_pairs) and len(by_page) == archived['support']['pages']
    groups = [dict(page=page, words=2*len(rows),
                   totals={form: {key: sum(r['readings'][form][key] for r in rows) for key in METRICS}
                           for form in FORMS})
              for page, rows in sorted(by_page.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    summaries = {form: {key: sampler([dict(glyphs=g['words'], gain_bits=g['totals'][form][key]) for g in groups],
                                     1242000) for key in METRICS} for form in FORMS}
    diagnostics = {form: {key: sum(row['readings'][form][key] for row in records)
                          for key in ('inert', 'query_other', 'query_units')} for form in FORMS}
    return dict(records=records, groups=groups, diagnostics=diagnostics, effects=summaries)


def decision(summaries):
    reading = summaries['dipl']
    attenuation = reading['attenuation']
    if attenuation['low'] > .15:
        return 'MATERIAL_ATTENUATION'
    if reading['collapsed']['low'] > .05 and attenuation['high'] < .15:
        return 'HISTORICAL_GAIN_RETAINED'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1242_registration.json')
    source, digest = historical.SOURCE, historical.DIGEST
    old = f'results/E1241/{phase}.json.gz'
    assert reg['sources'] == {source: digest} and set(reg['archives'][phase]) == {old}
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, expected in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'logs/', 'tests/', 'src/'))
        assert base.sha(path) == expected, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['outputs'] == {f'{OUT}/producer.json.gz': base.sha(f'{OUT}/producer.json.gz')}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=dict(reg['sources'], **reg['archives'][phase]), one_pass_each=True))
    start = time.monotonic()
    consumed = []

    def budget():
        assert time.monotonic()-start < 300

    try:
        consumed.append(source)
        blob = (ROOT / source).read_bytes()
        assert len(blob) <= 16*1024**2 and hashlib.sha256(blob).hexdigest() == digest
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            occurrences, excluded, statuses, decoded = exchange.read_occurrences(stream, budget)
        consumed.append(old)
        archived = json.loads(exchange.native.opened.archive.read_once(old, reg['archives'][phase][old]))
        prepared, unmatched, support = exchange.prepare(occurrences, audit)
        ledger = [{k: row[k] for k in ('id', 'page', 'fold', 'category')} for row in occurrences]
        assert statuses == historical.EXPECTED == archived['statuses']
        assert ledger == archived['accepted'] and excluded == archived['excluded']
        assert support == archived['support'] and support['passes'] and unmatched == archived['unmatched']
        assert [row for row, _ in prepared] == archived['pairs']
        result = evaluate(occurrences, prepared, archived, audit, budget)
        result['support'] = support
        summaries = {form: {k: row['summary'] for k, row in values.items()} for form, values in result['effects'].items()}
        outcome = decision(summaries)
        if audit:
            base.near(result, base.readgz(f'{OUT}/producer.json.gz'), 'historical coarsening')
            assert outcome == producer['outcome']
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        budget()
        assert (ROOT/path).stat().st_size < 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, support=support,
                       seconds=time.monotonic()-start, sources_consumed=consumed, outputs={path: base.sha(path)},
                       summaries=summaries, diagnostics=result['diagnostics'], decoded=decoded)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic()-start, sources_consumed=consumed, remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
