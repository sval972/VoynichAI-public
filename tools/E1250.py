"""Test cross-line leading-q retention at fixed spelling and flank margins."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import comb
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1248 as margins
from tools.E1249 import project

base, opened = margins.base, margins.opened
OUT = 'results/E1250'


def path_counts(links, marked):
    length = len(links)+1
    states = Counter({(bit, bit, 0): 1 for bit in (0, 1) if bit <= marked <= bit+length-1})
    for i, link in enumerate(links, 2):
        extended = Counter()
        for (used, previous, score), n in states.items():
            for bit in (0, 1):
                if used+bit <= marked <= used+bit+length-i:
                    extended[used+bit, bit, score+int(link and previous == bit)] += n
        states = extended
    counts = Counter()
    for (used, _, score), n in states.items():
        assert used == marked
        counts[score] += n
    return counts


def exhaustive_counts(links, marked):
    pairs = [(i, i+1) for i, link in enumerate(links) if link]
    counts = Counter()
    for selected in combinations(range(len(links)+1), marked):
        chosen = set(selected)
        counts[sum((a in chosen) == (b in chosen) for a, b in pairs)] += 1
    return counts


def cell(rows, ranks, audit):
    ordered = sorted(rows, key=lambda r: (r['source_index'], r['position']))
    gaps = [ranks[b['source_index']]-ranks[a['source_index']] for a, b in zip(ordered, ordered[1:])]
    links = [gap > 0 for gap in gaps]
    marks = [row['q'] for row in ordered]
    marked = sum(marks)
    bound = comb(len(ordered), marked)
    record = dict(slots=[[r['source_index'], r['position'], r['locus']] for r in ordered],
                  marked=marked, admitted_line_gaps=gaps, assignments=bound)
    if bound > margins.CHOICE_CAP:
        return dict(record, status='OVER_CAP')
    counts = exhaustive_counts(links, marked) if audit else path_counts(links, marked)
    observed = sum(link and a == b for link, a, b in zip(links, marks, marks[1:]))
    assert sum(counts.values()) == bound and counts[observed] > 0
    return dict(record, status='VARIABLE' if len(counts) > 1 else 'CONSTANT',
                observed=observed, counts=[[score, n] for score, n in sorted(counts.items())])


def prepare(archive, audit, budget):
    empty = defaultdict(list)
    for row in archive['empty']:
        empty[row['page']].append(row)
    pages, groups = [], set()
    variable = over_cap = eligible_links = variable_links = eligible_slots = 0
    seen = set()
    for page in archive['pages']:
        name, rows = page['page'], page['slots']
        assert name not in seen and all(row['page'] == name for row in rows)
        seen.add(name)
        all_rows = rows + empty.pop(name, [])
        flags = project(all_rows)
        ranks = {index: rank for rank, index in enumerate(sorted({r['source_index'] for r in all_rows}))}
        strata = defaultdict(list)
        assert len({r['group'] for r in rows}) == 1
        for row in rows:
            assert row['base']
            following = None if row['terminal'] else flags[row['source_index'], row['position']][1]
            strata[tuple(row['base']), row['role'], row['previous_y'], following].append(row)
        records = []
        for key, slots in sorted(strata.items()):
            budget()
            record = cell(slots, ranks, audit)
            record['key'] = [list(key[0]), *key[1:]]
            links = sum(gap > 0 for gap in record['admitted_line_gaps'])
            eligible_slots += len(slots)
            eligible_links += links
            if record['status'] == 'VARIABLE':
                variable += 1
                variable_links += links
                groups.add(rows[0]['group'])
            over_cap += record['status'] == 'OVER_CAP'
            records.append(record)
        pages.append(dict(page=name, group=rows[0]['group'], components=records))
    for rows in empty.values():
        project(rows)
    assert eligible_slots == archive['support']['eligible']
    support = dict(eligible_slots=eligible_slots, eligible_links=eligible_links, variable=variable,
                   variable_links=variable_links, groups=len(groups), over_cap=over_cap,
                   passes=variable >= 12 and len(groups) >= 6)
    return dict(pages=pages, empty_only_pages=sorted(empty), support=support)


def analyze(results):
    outcome, summaries = margins.analyze(results)
    names = {'LOCAL_SWITCH_SUPPORTED': 'RETENTION_SUPPORTED', 'LOCAL_AVOID_SUPPORTED': 'AVOIDANCE_SUPPORTED',
             'UNASSESSABLE_MARGIN_SUPPORT': 'UNASSESSABLE_RETENTION_SUPPORT', 'UNRESOLVED': 'UNRESOLVED'}
    for value in results.values():
        if 'effect' in value:
            value['effect']['copy_lr'] = value['effect'].pop('switch_lr')
    for summary in summaries.values():
        summary['copy_lr'] = summary.pop('switch_lr')
    return names[outcome], summaries


def run(audit, read, write, budget, prior=None):
    results = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    outcome, summaries = analyze(results)
    for view, result in results.items():
        if prior is not None:
            base.near(result, prior(view), view)
        write(view, result)
    return dict(outcome=outcome, summaries=summaries,
                support={view: r['support'] for view, r in results.items()})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1250_registration.json')
    closure = base.load('data/metadata/E1248_exposure_and_closure.json')
    assert not reg['sources'] and reg['passes_per_file'] == dict(producer=1, auditor=1)
    assert closure['result'] == 'LOCAL_SWITCH_SUPPORTED_AUDIT_PASS' and closure['remaining'] == 0
    allowed = reg['archives'][phase]
    assert allowed == closure[phase]['outputs']
    assert set(allowed) == {f'results/E1248/{phase}/{view}.json.gz' for view in base.VIEWS}
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1248/{phase}/{view}.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    def write(view, result):
        path = f'{OUT}/{phase}/{view}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2

    try:
        prior = (lambda view: base.readgz(f'{OUT}/producer/{view}.json.gz')) if audit else None
        result = run(audit, read, write, budget, prior)
        assert set(consumed) == set(allowed)
        if audit:
            base.near(result, {k: producer[k] for k in result}, 'receipt')
        receipt = dict(result, status='AUDIT_PASS' if audit else 'COMPLETE', outputs=outputs,
                       sources_consumed=consumed, seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_q_retention import fixture
    saved = {}
    inputs = fixture()
    produced = run(False, lambda _: inputs,
                   lambda view, result: saved.update({view: json.loads(json.dumps(result))}), lambda: None)
    audited = run(True, lambda _: inputs, lambda *_: None, lambda: None, saved.__getitem__)
    assert produced == audited and produced['outcome'] == 'RETENTION_SUPPORTED', produced
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
