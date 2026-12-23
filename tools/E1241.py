"""Matched suffix exchanges in two aligned readings of historical text."""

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
from tools import E1200 as historical, E1240 as native

FORMS = historical.FORMS
base = historical.base
OUT = 'results/E1241'


def read_occurrences(lines, budget):
    seen = set()
    occurrences, exclusions, statuses = [], [], Counter()
    decoded = 0
    for raw in lines:
        decoded += len(raw)
        assert decoded <= 192 * 1024**2
        row = json.loads(raw)
        identity, status, page = row['record_id'], row['status'], row['page_event_path']
        assert identity not in seen
        seen.add(identity)
        statuses[status] += 1
        if status == 'accepted':
            category = row['class']
            assert page and all(isinstance(row[k], str) and row[k] for k in FORMS)
            assert category in ('unchanged', 'marked_changed')
            assert (row['facs'] == row['dipl']) == (category == 'unchanged')
            statuses[category] += 1
            occurrences.append(dict(id=identity, page=page, fold=historical.fold(page), category=category,
                                    words=tuple(tuple(row[k]) for k in FORMS)))
        else:
            exclusions.append(dict(id=identity, page=page, status=status, reason=row['reason']))
        if len(seen) % 1000 == 0:
            budget()
    return occurrences, exclusions, statuses, decoded


def matched_key(row):
    return row['page'], tuple((len(word), word[1:3], word[-1]) for word in row['words'])


def paired_occurrences(occurrences, audit):
    groups = defaultdict(list)
    for row in occurrences:
        if min(map(len, row['words'])) >= native.CUT+2:
            groups[matched_key(row)].append(row)
    pairs, unmatched = [], []
    for bucket, rows in sorted(groups.items()):
        pending = sorted(rows, key=lambda row: row['id'])
        while pending:
            a, *pending = pending
            def eligible(b):
                return all(p[0] != q[0] for p, q in zip(a['words'], b['words'], strict=True))
            if audit:
                indices = [i for i, b in enumerate(pending) if eligible(b)]
                partner = min(indices, default=None)
            else:
                partner = next((i for i, b in enumerate(pending) if eligible(b)), None)
            if partner is None:
                unmatched.append(a['id'])
            else:
                b = pending.pop(partner)
                assert matched_key(a) == matched_key(b) == bucket and a['fold'] == b['fold']
                pairs.append((a, b))
    return pairs, unmatched


def orbit(a, b, audit):
    assert matched_key(a) == matched_key(b)
    alternatives = []
    for x, y in zip(a['words'], b['words'], strict=True):
        # The preceding context is left fixed. This edition's aligned record
        # does not establish line roles, so a common sentinel is sufficient
        # to verify the local event identity.
        common = dict(group=a['page'], fold=a['fold'], terminal=False, previous='<START>')
        words, mutable = native.exchange(dict(common, source_index=a['id'], word=x),
                                         dict(common, source_index=b['id'], word=y), audit)
        alternatives.append((words, mutable))
    return alternatives


def prepare(occurrences, audit):
    pairs, unmatched = paired_occurrences(occurrences, audit)
    prepared = []
    for a, b in pairs:
        alternatives = orbit(a, b, audit)
        words = [item[0] for item in alternatives]
        flags = [item[1] for item in alternatives]
        digest = hashlib.sha256(json.dumps(words, separators=(',', ':'), ensure_ascii=True).encode()).hexdigest()
        design = dict(ids=[a['id'], b['id']], page=a['page'], fold=a['fold'],
                      categories=[a['category'], b['category']], mutable=flags, sha256=digest)
        prepared.append((design, words))
    active = [row for row, _ in prepared if all(row['mutable'])]
    pages = len({row['page'] for row in active})
    eligible = sum(min(map(len, row['words'])) >= native.CUT+2 for row in occurrences)
    assert eligible == 2*len(prepared)+len(unmatched)
    support = dict(eligible=eligible, formed=len(prepared), mutable=len(active), pages=pages,
                   unmatched=len(unmatched), passes=len(active) >= 100 and pages >= 15)
    return prepared, unmatched, support


def evaluate(occurrences, prepared, audit, budget):
    vocabulary = [[Counter(row['words'][i] for row in occurrences if row['fold'] != fold)
                   for i in range(len(FORMS))] for fold in range(5)]
    groups, records = defaultdict(list), []
    totals = {form: dict(original=0, exchanged=0, words=0) for form in FORMS}
    for design, alternatives in prepared:
        if not all(design['mutable']):
            continue
        counts = [[vocabulary[design['fold']][i][word] for word in words]
                  for i, words in enumerate(alternatives)]
        hits = []
        for form, form_counts in zip(FORMS, counts, strict=True):
            original = sum(n > 0 for n in form_counts[:2])
            exchanged = sum(n > 0 for n in form_counts[2:])
            hits.append(original-exchanged)
            totals[form]['original'] += original
            totals[form]['exchanged'] += exchanged
            totals[form]['words'] += 2
        gains = dict(zip((*FORMS, 'facs_minus_dipl'), (*hits, hits[0]-hits[1]), strict=True))
        groups[design['page']].append(gains)
        records.append(dict(ids=design['ids'], counts=counts, gains=gains))
        budget()
    keys = (*FORMS, 'facs_minus_dipl')
    pages = [dict(page=page, words=2*len(rows), gains={key: sum(row[key] for row in rows) for key in keys})
             for page, rows in sorted(groups.items())]
    sampler = base.reference_bootstrap if audit else base.bootstrap
    effects = {key: sampler([dict(glyphs=row['words'], gain_bits=row['gains'][key]) for row in pages], 1241000)
               for key in keys}
    return dict(records=records, pages=pages, effects=effects, totals=totals)


def decision(primary):
    if primary['mean'] > .05 and primary['low'] > 0:
        return 'HISTORICAL_ATTESTATION_GAIN'
    if primary['mean'] < -.05 and primary['high'] < 0:
        return 'HISTORICAL_EXCHANGED_GAIN'
    if primary['low'] >= -.03 and primary['high'] <= .03:
        return 'HISTORICAL_ATTESTATION_EQUIVALENT'
    return 'UNRESOLVED'


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1241_registration.json')
    source, digest = historical.SOURCE, historical.DIGEST
    assert reg['sources'] == {source: digest} and reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, expected in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'logs/', 'tests/', 'src/'))
        assert base.sha(path) == expected, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['outputs'] == {f'{OUT}/producer.json.gz': base.sha(f'{OUT}/producer.json.gz')}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()

    def budget():
        assert time.monotonic()-start < 300

    try:
        blob = (ROOT / source).read_bytes()
        assert len(blob) <= 16*1024**2 and hashlib.sha256(blob).hexdigest() == digest
        with gzip.GzipFile(fileobj=io.BytesIO(blob)) as stream:
            occurrences, excluded, statuses, decoded = read_occurrences(stream, budget)
        assert statuses == historical.EXPECTED and len({row['page'] for row in occurrences}) == 123
        prepared, unmatched, support = prepare(occurrences, audit)
        ledger = [{k: row[k] for k in ('id', 'page', 'fold', 'category')} for row in occurrences]
        result = dict(accepted=ledger, excluded=excluded, pairs=[row for row, _ in prepared],
                      unmatched=unmatched, support=support, statuses=statuses)
        summary, outcome = {}, 'UNASSESSABLE_HISTORICAL_SUPPORT'
        if support['passes']:
            result.update(evaluate(occurrences, prepared, audit, budget))
            summary = {name: row['summary'] for name, row in result['effects'].items()}
            outcome = decision(summary['dipl'])
        result['outcome'] = outcome
        if audit:
            base.near(result, base.readgz(f'{OUT}/producer.json.gz'), 'historical exchange')
            assert outcome == producer['outcome']
        path = f'{OUT}/{phase}.json.gz'
        base.write(path, result, True)
        budget()
        assert (ROOT/path).stat().st_size < 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=outcome, support=support,
                       seconds=time.monotonic()-start, sources_consumed=[source], outputs={path: base.sha(path)},
                       totals=result.get('totals', {}), summary=summary, decoded=decoded)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, message=str(error),
                   seconds=time.monotonic()-start, sources_consumed=[source], remaining_passes_retired=True))
        raise


if __name__ == '__main__':
    main('--audit' in sys.argv)
