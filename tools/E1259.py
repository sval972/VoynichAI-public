"""Factor the original context-to-edge probability ratio at fixed edge glyphs."""

from collections import defaultdict
from fractions import Fraction
import json
from math import fsum
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1258 as ordering

base, opened = ordering.base, ordering.opened
OUT = 'results/E1259'
STUDIES = ('E1255', 'E1258')
NAMES = ('near_edge', 'interior', 'total')


def edge_pair(word):
    assert len(word) >= 3
    return word[1], word[-2]


def factors(forms, context, position, audit):
    assert len(forms) == len(context) == len(position) and len(forms) > 1
    assert sum(context) == sum(position) == 1 and min(context) > 0 and min(position) > 0
    pairs = [edge_pair(word) for word in forms]
    classes = {}
    if audit:
        classes = {pair: [i for i, candidate in enumerate(pairs) if candidate == pair] for pair in sorted(set(pairs))}
    else:
        for i, pair in enumerate(pairs):
            classes.setdefault(pair, []).append(i)
    by_candidate = {}
    for members in classes.values():
        context_mass = sum(context[i] for i in members)
        position_mass = sum(position[i] for i in members)
        edge_ratio = context_mass/position_mass
        n = len(members)
        for i in members:
            assert position[i]*n == position_mass
            inner_ratio = (n*context[i]/context_mass if audit
                           else (context[i]/context_mass)/(position[i]/position_mass))
            total = context[i]/position[i]
            assert edge_ratio*inner_ratio == total
            by_candidate[i] = (edge_ratio, inner_ratio, total, n)
    return by_candidate, len(classes)


def signatures(record):
    return record['first'], record['last'], tuple(tuple(row) for row in record['transitions'])


def occurrence_key(row):
    return row['source_index'], row['position'], row['locus'], row['group'], row['fold']


def calculate(original, saved, audit, budget):
    archive = {signatures(record): record for record in original['classes'] if record['status'] == 'VARIABLE'}
    assert len(archive) == len(saved['classes']) == original['support']['variable']
    assert original['support'] == saved['support']
    rows, groups = [], defaultdict(list)
    edge_variable = inner_variable = 0
    edge_classes = inner_classes = 0
    inner_groups = defaultdict(list)
    for record in saved['classes']:
        budget()
        first, last, edges = record['signature']
        key = first, last, tuple(tuple(row) for row in edges)
        source = archive.pop(key)
        forms = [tuple(word) for word in source['variants']]
        assert all(ordering.exact.signature(word) == key for word in forms)
        lookup = {occurrence_key(r): tuple(r['word']) for r in source['occurrences']}
        assert len(lookup) == len(record['occurrences']) == len(source['occurrences'])
        tables = {}
        n_edge_pairs = len({edge_pair(w) for w in forms})
        for fold, ps in record['by_fold'].items():
            p, q = [[Fraction(s) for s in model] for model in ps]
            by_candidate, n = factors(forms, p, q, audit)
            assert n == n_edge_pairs
            tables[int(fold)] = by_candidate
        assert set(tables) == {row['fold'] for row in source['occurrences']}
        edge_classes += n_edge_pairs > 1
        class_inner = False
        for row in record['occurrences']:
            i = row['candidate']
            assert 0 <= i < len(forms) and lookup.pop(occurrence_key(row)) == forms[i]
            edge, inner, total, n_inner = tables[row['fold']][i]
            gains = [ordering.bits(r) for r in (edge, inner, total)]
            assert abs(gains[2]-row['gains']['context_edge']) < 1e-9
            assert abs(gains[2]-gains[0]-gains[1]) < 1e-9
            groups[row['group']].append(gains)
            edge_variable += n_edge_pairs > 1
            inner_variable += n_inner > 1
            if n_inner > 1:
                class_inner = True
                inner_groups[row['group']].append(gains[1])
            rows.append(dict(source_index=row['source_index'], position=row['position'], locus=row['locus'],
                             group=row['group'], fold=row['fold'], second_penultimate=list(edge_pair(forms[i])),
                             candidate=i, edge_bins=n_edge_pairs, inner_variants=n_inner,
                             ratios=dict(zip(NAMES, map(str, (edge, inner, total)), strict=True)),
                             gains=dict(zip(NAMES, gains, strict=True))))
        assert not lookup
        inner_classes += class_inner
    assert not archive
    assert len(rows) == original['support']['words'] and len(groups) == original['support']['groups']
    group_records = [dict(group=group, n=len(values),
                          sums={name: fsum(row[i] for row in values) for i, name in enumerate(NAMES)})
                     for group, values in sorted(groups.items())]
    equal_group = {k: fsum(g['sums'][k]/g['n'] for g in group_records)/len(group_records) for k in NAMES}
    pooled = {k: fsum(g['sums'][k] for g in group_records)/len(rows) for k in NAMES}
    assert abs(equal_group['total']-saved['summaries']['context_edge']['mean']) < 1e-9
    assert abs(pooled['total']-saved['summaries']['context_edge']['pooled']) < 1e-9
    subset_mean = (fsum(fsum(v)/len(v) for v in inner_groups.values())/len(inner_groups)
                   if inner_groups else None)
    summary = dict(words=len(rows), groups=len(groups), edge_variable_words=edge_variable,
                   edge_variable_classes=edge_classes, interior_variable_words=inner_variable,
                   interior_variable_classes=inner_classes, interior_variable_groups=len(inner_groups),
                   equal_group=equal_group, pooled=pooled, interior_subset_mean=subset_mean)
    return dict(summary=summary, occurrences=rows, group_records=group_records)


def run(audit, read, budget):
    paired = read('E1258', None)
    assert paired['outcome'] == 'UNRESOLVED'
    return {view: calculate(read('E1255', view), paired['results'][view], audit, budget)
            for view in base.VIEWS}


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1259_registration.json')
    assert not reg['sources'] and reg['passes_per_file'] == dict(producer=1, auditor=1)
    allowed = reg['archives'][phase]
    original = {}
    for study, status in zip(STUDIES, ('UNRESOLVED_AUDIT_PASS', 'UNRESOLVED_AUDIT_PASS'), strict=True):
        closure = base.load(f'data/metadata/{study}_exposure_and_closure.json')
        assert closure['result'] == status and closure['remaining'] == 0
        original.update(closure[phase]['outputs'])
    assert allowed == original
    assert set(allowed) == {f'results/E1255/{phase}/{view}.json.gz' for view in base.VIEWS} | {f'results/E1258/{phase}.json.gz'}
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    producer_path = f'{OUT}/producer.json.gz'
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        assert producer['outputs'] == {producer_path: base.sha(producer_path)}
    base.write(f'{OUT}/{phase}_started.json', dict(sources=allowed, one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(study, view):
        path = f'results/{study}/{phase}/{view}.json.gz' if view else f'results/{study}/{phase}.json.gz'
        assert path in allowed and path not in consumed
        base.write(f'{OUT}/{phase}/{study}_{view}_source_started.json', dict(path=path, digest=allowed[path]))
        consumed.append(path)
        return json.loads(opened.archive.read_once(path, allowed[path]))

    try:
        result = run(audit, read, budget)
        assert set(consumed) == set(allowed)
        path = f'{OUT}/{phase}.json.gz'
        if audit:
            base.near(result, base.readgz(producer_path), 'word edge accounting')
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2
        receipt = dict(status='AUDIT_PASS' if audit else 'COMPLETE', outcome='EXACT_EDGE_ACCOUNTING_COMPLETE',
                       summaries={view: row['summary'] for view, row in result.items()}, outputs=outputs, sources_consumed=consumed,
                       seconds=time.monotonic()-start)
        base.write(f'{OUT}/{phase}_complete.json', receipt)
        print(json.dumps(receipt, indent=2))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__,
                   message=str(error), outputs=outputs, sources_consumed=consumed, remaining_passes_retired=True))
        raise


def fixture_check():
    from tests.test_word_edge_accounting import fixture
    inputs = fixture()
    reader = lambda study, view: inputs[study, view]
    produced = run(False, reader, lambda: None)
    audited = run(True, reader, lambda: None)
    base.near(json.loads(json.dumps(produced)), audited, 'fixture')
    assert all(r['summary']['interior_variable_words'] > 0 for r in produced.values())
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
