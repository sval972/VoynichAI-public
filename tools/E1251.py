"""Calibrate the cross-line retention diagnostic on explicit abbreviations."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1200 as historical, E1250 as retention

base, opened = retention.base, retention.opened
OUT = 'results/E1251'
RUNS = 'results/E013/v1/runs.jsonl.gz'
SOURCES = {historical.SOURCE: historical.DIGEST,
           RUNS: '654a1961b45e8bf9e6caf771cde5350b5d2da0642bb71712d09841ffa382057f'}


def aligned_rows(lines, audit, budget):
    accepted, excluded, statuses = {}, [], Counter()
    last_start = -1
    seen = set()
    for i, raw in enumerate(lines):
        if i % 1000 == 0:
            budget()
        row = json.loads(raw)
        identity = row['record_id']
        assert identity not in seen and row['byte_start'] > last_start
        seen.add(identity)
        last_start = row['byte_start']
        statuses[row['status']] += 1
        if row['status'] == 'excluded':
            assert row['reason']
            excluded.append(dict(record_id=identity, page=row['page_event_path'],
                                 line=row['line_event_path'], reason=row['reason']))
            continue
        assert row['status'] == 'accepted' and row['page_event_path'] and row['line_event_path']
        assert row['class'] in ('marked_changed', 'unchanged')
        marked = row['class'] == 'marked_changed'
        assert marked == bool(row['spans']) == (row['facs'] != row['dipl'])
        assert row['facs'] and row['dipl']
        chunks, spans = row['outside_chunks'], row['spans']
        assert len(chunks) == len(spans)+1
        for form in historical.FORMS:
            marks = [span[form]['text'] for span in spans]
            assert all(marks)
            if audit:
                rebuilt = chunks[0] + ''.join(m + c for m, c in zip(marks, chunks[1:], strict=True))
            else:
                rebuilt = ''.join(chunk + mark for chunk, mark in zip(chunks, [*marks, ''], strict=True))
            assert rebuilt == row[form]
        statuses[row['class']] += 1
        accepted[identity] = (row['page_event_path'], row['line_event_path'], last_start, row['dipl'], marked, i)
    return accepted, excluded, dict(statuses)


def project(accepted, runs, audit, budget):
    cells, line_order, first = defaultdict(list), defaultdict(dict), []
    for page, line, *_ in accepted.values():
        if line not in line_order[page]:
            line_order[page][line] = len(line_order[page])
        assert line_order[page][line] == len(line_order[page])-1
    sequence = iter(accepted)
    for i, raw in enumerate(runs):
        if i % 1000 == 0:
            budget()
        run = json.loads(raw)
        page, line, ids = run['page_event_path'], run['line_event_path'], run['record_ids']
        assert run['run_id'] == f'run{i}' and ids
        assert all(next(sequence, None) == identity and accepted[identity][:2] == (page, line)
                   for identity in ids)
        assert all(accepted[b][5] == accepted[a][5]+1 for a, b in zip(ids, ids[1:]))
        first.append(ids[0])
        rank = line_order[page][line]
        if audit:
            context = [(j, accepted[ids[j-1]][3], accepted[ids[j+1]][3] if j+1 < len(ids) else None)
                       for j in range(1, len(ids))]
        else:
            words = [accepted[identity][3] for identity in ids]
            context = list(enumerate(zip(words[:-1], [*words[2:], None]), 1))
            context = [(j, previous, following) for j, (previous, following) in context]
        for j, previous, following in context:
            identity = ids[j]
            _, _, position, word, marked, _ = accepted[identity]
            role = 'LAST' if following is None else 'SECOND' if j == 1 else 'INTERIOR'
            key = page, word, role, previous[-1], following[-1] if following is not None else None
            cells[key].append(dict(source_index=rank, position=position, locus=identity, q=marked))
    assert next(sequence, None) is None
    return cells, first, line_order


def prepare(alignment, runs, audit, budget, known_population=True):
    accepted, excluded, statuses = aligned_rows(alignment, audit, budget)
    cells, first, line_order = project(accepted, runs, audit, budget)
    if known_population:
        assert statuses == historical.EXPECTED and len(line_order) == 123 and len(first) == 11347
    records, pages = [], set()
    variable = eligible_links = variable_links = over_cap = targets = 0
    ranks = {i: i for i in range(max(map(len, line_order.values()), default=0))}
    word_hashes = {}
    for (page, word, role, previous, following), rows in sorted(cells.items()):
        budget()
        digest = hashlib.sha256(word.encode()).hexdigest()
        assert word_hashes.setdefault(digest, word) == word
        value = retention.cell(rows, ranks, audit)
        value.update(page=page, key=[digest, role, previous, following])
        targets += len(rows)
        links = sum(gap > 0 for gap in value['admitted_line_gaps'])
        eligible_links += links
        if value['status'] == 'VARIABLE':
            variable += 1
            variable_links += links
            pages.add(page)
        over_cap += value['status'] == 'OVER_CAP'
        records.append(value)
    assert targets+len(first) == len(accepted)
    support = dict(accepted=len(accepted), excluded=len(excluded), runs=len(first), targets=targets,
                   page_events=len(line_order), variable=variable, variable_pages=len(pages),
                   eligible_links=eligible_links, variable_links=variable_links, over_cap=over_cap,
                   passes=variable >= 12 and len(pages) >= 6)
    return dict(records=records, omitted_run_initial=first, excluded=excluded, statuses=statuses, support=support)


def analyze(result):
    if not result['support']['passes']:
        return 'UNASSESSABLE_HISTORICAL_RETENTION', {}
    value = retention.margins.effect(r for r in result['records'] if r['status'] == 'VARIABLE')
    value['copy_lr'] = value.pop('switch_lr')
    tails = [Fraction(value[direction]['exact']) for direction in ('upper', 'lower')]
    adjusted = dict(zip(('upper', 'lower'), retention.margins.holm(tails)))
    value['holm'] = {k: retention.margins.rational(v) for k, v in adjusted.items()}
    result['effect'] = value
    summary = {k: v for k, v in value.items() if k != 'distribution'}
    for direction, favored, other, outcome in (
        ('upper', 'copy_lr', 'avoid_lr', 'HISTORICAL_RETENTION_SUPPORTED'),
        ('lower', 'avoid_lr', 'copy_lr', 'HISTORICAL_AVOIDANCE_SUPPORTED'),
    ):
        if adjusted[direction] <= Fraction(1, 20) and Fraction(value[favored]['exact']) > max(
                1, Fraction(value[other]['exact'])):
            return outcome, summary
    return 'UNRESOLVED', summary


def run(alignment, runs, audit, budget, known_population=True):
    result = prepare(alignment, runs, audit, budget, known_population)
    result['outcome'], summary = analyze(result)
    return result, summary


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1251_registration.json')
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
            result, summary = run(alignment, runs, audit, budget)
        assert set(consumed) == set(SOURCES)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'historical retention')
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
    from tests.test_historical_retention import fixture
    alignment, runs = fixture()
    produced = run(alignment, runs, False, lambda: None, False)
    audited = run(alignment, runs, True, lambda: None, False)
    assert json.loads(json.dumps(produced)) == list(audited)
    assert produced[0]['outcome'] == 'HISTORICAL_RETENTION_SUPPORTED'
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
