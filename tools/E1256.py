"""Compare within-word transition classes in the paired historical edition."""

from collections import Counter, defaultdict
import hashlib
import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1251 as historical
from tools import E1255 as exact

base, opened = exact.base, exact.opened
OUT = 'results/E1256'
FORMS = historical.historical.FORMS
SOURCES = historical.SOURCES
SEED = 1256000


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(',', ':')).encode()).hexdigest()


def targets(alignment, runs, audit, budget, known_population):
    accepted, exclusions, statuses = {}, [], Counter()
    seen = set()
    previous_start = -1
    for i, raw in enumerate(alignment):
        if i % 1000 == 0:
            budget()
        row = json.loads(raw)
        identity, start = row['record_id'], row['byte_start']
        assert identity not in seen and start > previous_start
        previous_start = start
        seen.add(identity)
        page, line = row['page_event_path'], row['line_event_path']
        status = row['status']
        statuses[status] += 1
        if status == 'excluded':
            assert row['reason']
            exclusions.append(dict(id=identity, page=page, line=line, reason=row['reason']))
            continue
        assert status == 'accepted' and page and line
        chunks, spans = row['outside_chunks'], row['spans']
        marked = row['class'] == 'marked_changed'
        assert row['class'] in ('marked_changed', 'unchanged')
        assert marked == bool(spans) == (row['facs'] != row['dipl'])
        assert len(chunks) == len(spans)+1
        for form in FORMS:
            marks = [span[form]['text'] for span in spans]
            assert all(marks) and row[form]
            rebuilt = (chunks[0]+''.join(m+c for m, c in zip(marks, chunks[1:], strict=True)) if audit
                       else ''.join(c+m for c, m in zip(chunks, [*marks, ''], strict=True)))
            assert rebuilt == row[form]
        statuses[row['class']] += 1
        accepted[identity] = dict(id=identity, page=page, line=line, index=i, category=row['class'],
                                  forms={form: tuple(row[form]) for form in FORMS})
    sequence = iter(accepted)
    pages, omitted, words = set(), [], []
    page_folds = {}
    for j, raw in enumerate(runs):
        if j % 1000 == 0:
            budget()
        run = json.loads(raw)
        ids = run['record_ids']
        page, line = run['page_event_path'], run['line_event_path']
        assert run['run_id'] == f'run{j}' and ids
        assert all(next(sequence, None) == identity for identity in ids)
        rows = [accepted[identity] for identity in ids]
        assert all(r['page'] == page and r['line'] == line for r in rows)
        assert all(b['index'] == a['index']+1 for a, b in zip(rows, rows[1:]))
        if page not in page_folds:
            page_folds[page] = historical.historical.fold(page)
        pages.add(page)
        omitted.append(dict(id=ids[0], page=page, line=line))
        words.extend(dict(r, fold=page_folds[page], run=run['run_id']) for r in rows[1:])
    assert next(sequence, None) is None and len(words)+len(omitted) == len(accepted)
    if known_population:
        assert statuses == historical.historical.EXPECTED and len(omitted) == 11347 and len(pages) == 123
    return words, dict(omitted_run_initial=omitted, exclusions=exclusions, statuses=dict(statuses),
                       original_pages=len(pages))


def inventory(words, form, audit, budget):
    members = defaultdict(list)
    for row in words:
        members[exact.signature(row['forms'][form])].append(row['id'])
    records, assigned, variants = {}, {}, {}
    for key, ids in sorted(members.items()):
        budget()
        identity = digest(key)
        assert identity not in records
        bounds, possible = exact.spellings(key, audit)
        status = 'VARIABLE' if len(possible) > 1 else 'SINGLETON' if possible else 'OVER_CAP'
        records[identity] = dict(class_id=identity, bounds=bounds, status=status, size=len(possible), occurrences=len(ids))
        if status == 'VARIABLE':
            variants[identity] = possible
        assigned.update((rid, identity) for rid in ids)
    return records, assigned, variants


def prepare(words, audit, budget):
    inventories = {form: inventory(words, form, audit, budget) for form in FORMS}
    dispositions, common, selections = [], [], Counter()
    contributing = {form: set() for form in FORMS}
    for row in words:
        classes = {form: inventories[form][1][row['id']] for form in FORMS}
        states = {form: inventories[form][0][classes[form]]['status'] for form in FORMS}
        variable = [form for form in FORMS if states[form] == 'VARIABLE']
        category = 'BOTH' if len(variable) == 2 else variable[0].upper()+'_ONLY' if variable else 'NEITHER'
        selections[category] += 1
        status = {k: row[k] for k in ('id', 'page', 'line', 'fold', 'category', 'run')}
        dispositions.append(dict(status, classes=classes, selection=category))
        if category == 'BOTH':
            common.append((row, classes))
            for form, identity in classes.items():
                assert row['forms'][form] in inventories[form][2][identity]
                contributing[form].add(identity)
    n_pages = len({row['page'] for row, _ in common})
    counts = {form: len(values) for form, values in contributing.items()}
    support = dict(selections={k: selections[k] for k in ('BOTH', 'FACS_ONLY', 'DIPL_ONLY', 'NEITHER')},
                   classes=counts, pages=n_pages, eligible=len(words),
                   over_cap={form: sum(r['status'] == 'OVER_CAP' for r in records.values())
                             for form, (records, _, _) in inventories.items()},
                   passes=len(common) >= 30 and min(counts.values()) >= 12 and n_pages >= 8)
    return dict(support=support, dispositions=dispositions,
                inventory={form: list(item[0].values()) for form, item in inventories.items()}), common, inventories


def evaluate(words, common, inventories, audit, budget):
    results, summaries = {}, {}
    for form in FORMS:
        forms = inventories[form][2]
        records = {}
        for row, classes in common:
            identity = classes[form]
            if identity not in records:
                records[identity] = dict(class_id=identity, status='VARIABLE',
                                         variants=[list(w) for w in forms[identity]], occurrences=[])
            records[identity]['occurrences'].append(dict(id=row['id'], group=row['page'],
                                                         fold=row['fold'], word=list(row['forms'][form])))
        result = dict(classes=list(records.values()), support=dict(groups=len({row['page'] for row, _ in common})))
        vocabulary = [dict(word=row['forms'][form], fold=row['fold']) for row in words]
        summaries[form] = exact.evaluate(vocabulary, result, SEED, audit, budget)
        for record in result['classes']:
            record['variant_hashes'] = [digest(word) for word in record.pop('variants')]
            for row in record['occurrences']:
                row['word_hash'] = digest(row.pop('word'))
        results[form] = result
    pairs = list(zip(*(results[form]['groups'] for form in FORMS), strict=True))
    assert all(a['group'] == b['group'] and a['words'] == b['words'] for a, b in pairs)
    sampler = base.reference_bootstrap if audit else base.bootstrap
    paired = sampler([dict(glyphs=a['words'], gain_bits=a['gains']['attestation']-b['gains']['attestation'])
                      for a, b in pairs], SEED)
    assert all(results[form]['contrasts']['attestation']['indices'] == paired['indices'] for form in FORMS)
    return results, summaries, paired


def run(alignment, runs, audit, budget, known_population=True):
    words, ledger = targets(alignment, runs, audit, budget, known_population)
    result, common, inventories = prepare(words, audit, budget)
    result.update(ledger)
    summaries = {}
    outcome = 'UNASSESSABLE_HISTORICAL_WORD_CLASS_SUPPORT'
    if result['support']['passes']:
        results, summaries, paired = evaluate(words, common, inventories, audit, budget)
        result.update(scored=results, paired=paired)
        outcomes = {'WHOLE_FORM_ATTESTATION_GAIN': 'HISTORICAL_FORM_GAIN',
                    'WHOLE_FORM_ATTESTATION_DEFICIT': 'HISTORICAL_FORM_DEFICIT', 'UNRESOLVED': 'UNRESOLVED'}
        outcome = outcomes[exact.decision(summaries)]
        summaries['facs_minus_dipl'] = paired['summary']
    result['outcome'] = outcome
    return result, summaries


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1256_registration.json')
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
        with read(historical.historical.SOURCE, 'alignment') as alignment, read(historical.RUNS, 'runs') as runs:
            result, summary = run(alignment, runs, audit, budget)
        assert set(consumed) == set(SOURCES)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'historical word classes')
            assert result['outcome'] == producer['outcome']
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 32*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome=result['outcome'],
                       summary=summary, support=result['support'], seconds=time.monotonic()-start,
                       decoded=decoded, sources_consumed=consumed, outputs=outputs)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_historical_word_transitions import fixture
    alignment, runs = fixture()
    produced = run(alignment, runs, False, lambda: None, False)
    audited = run(alignment, runs, True, lambda: None, False)
    base.near(json.loads(json.dumps(produced)), list(audited), 'fixture')
    assert produced[0]['outcome'] == 'HISTORICAL_FORM_GAIN'
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
