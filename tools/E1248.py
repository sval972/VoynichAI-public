"""Compare local q placement after conditioning on line and form margins."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, product
import json
from math import comb, log2, prod
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.statistics.q_prefix_conditioning import holm, rational
from tools import E1240 as native

base, opened = native.base, native.opened
OUT = 'results/E1248'
CHOICE_CAP = 50_000


def components(edges):
    incident = defaultdict(set)
    margins = Counter()
    for i, (line, cell, _, marked) in enumerate(edges):
        for vertex in (line, cell):
            incident[vertex].add(i)
            margins[vertex] += marked

    fixed = {}
    todo = list(incident)
    while todo:
        vertex = todo.pop()
        degree = len(incident[vertex])
        assert 0 <= margins[vertex] <= degree
        if not degree or margins[vertex] not in (0, degree):
            continue
        value = int(margins[vertex] == degree)
        for i in sorted(incident[vertex]):
            assert edges[i][3] == value
            fixed[i] = value
            for endpoint in edges[i][:2]:
                incident[endpoint].remove(i)
                margins[endpoint] -= value
                todo.append(endpoint)

    pending = set(range(len(edges))) - fixed.keys()
    groups = []
    for i in sorted(pending):
        if i not in pending:
            continue
        ids, vertices, frontier = set(), set(), [edges[i][0]]
        while frontier:
            vertex = frontier.pop()
            if vertex in vertices:
                continue
            vertices.add(vertex)
            for j in incident[vertex]:
                ids.add(j)
                frontier.extend(edges[j][:2])
        pending.difference_update(ids)
        groups.append((sorted(ids), {v: margins[v] for v in vertices}))
    return sorted(fixed), groups


def choices(ids, edges, margins, side):
    vertices = defaultdict(list)
    for i in ids:
        vertices[edges[i][side]].append(i)
    budget = prod(comb(len(rows), margins[v]) for v, rows in vertices.items())
    return vertices, budget


def line_counts(vertices, edges, margins):
    cells = sorted(v for v in margins if isinstance(v, tuple))
    cell_index = {cell: i for i, cell in enumerate(cells)}
    lines = list(vertices)

    @cache
    def visit(index, left):
        if index == len(lines):
            return Counter({0: 1}) if not any(left) else Counter()
        line = lines[index]
        counts = Counter()
        for selected in combinations(vertices[line], margins[line]):
            residual = list(left)
            for i in selected:
                residual[cell_index[edges[i][1]]] -= 1
            if min(residual) >= 0:
                score = sum(edges[i][2] for i in selected)
                for future, count in visit(index+1, tuple(residual)).items():
                    counts[score+future] += count
        return counts

    counts = visit(0, tuple(margins[c] for c in cells))
    visit.cache_clear()
    return counts


def form_counts(vertices, edges, margins):
    counts = Counter()
    line_margins = {edges[i][0]: margins[edges[i][0]] for rows in vertices.values() for i in rows}
    options = [combinations(rows, margins[cell]) for cell, rows in vertices.items()]
    for selections in product(*options):
        selected = [i for choice in selections for i in choice]
        if Counter(edges[i][0] for i in selected) == line_margins:
            counts[sum(edges[i][2] for i in selected)] += 1
    return counts


def allocation(edges, audit, budget_check):
    fixed, groups = components(edges)
    result = []
    for ids, margins in groups:
        budget_check()
        lines, line_budget = choices(ids, edges, margins, 0)
        forms, form_budget = choices(ids, edges, margins, 1)
        record = dict(slots=ids, choice_bounds=[line_budget, form_budget])
        if max(line_budget, form_budget) > CHOICE_CAP:
            record['status'] = 'OVER_CAP'
        else:
            counts = form_counts(forms, edges, margins) if audit else line_counts(lines, edges, margins)
            observed = sum(edges[i][2] * edges[i][3] for i in ids)
            assert counts[observed] > 0
            record.update(status='VARIABLE' if len(counts) > 1 else 'CONSTANT_SCORE',
                          observed=observed, counts=[[score, n] for score, n in sorted(counts.items())])
        result.append(record)
    return fixed, result


def prepare(frame, audit, budget_check):
    occurrences, excluded = native.project(frame, audit)
    identities = {row['source_index']: row['page'] for row in frame}
    pages = defaultdict(list)
    empty = []
    for row in occurrences:
        word = row['word']
        marked = word[0] == 'q'
        skeleton = word[1:] if marked else word
        role = 'LAST' if row['terminal'] else 'SECOND' if row['position'] == 1 else 'INTERIOR'
        page = identities[row['source_index']]
        entry = dict(native.occurrence_id(row), page=page, base=list(skeleton), role=role,
                     previous_y=row['previous'] == 'y', q=marked)
        if skeleton:
            assert word[-1] == skeleton[-1]
            pages[page].append(entry)
        else:
            empty.append(entry)

    result = []
    active, groups = [], set()
    for page, rows in sorted(pages.items()):
        edges = [(row['source_index'], (tuple(row['base']), row['role']), row['previous_y'], row['q'])
                 for row in rows]
        fixed, partition = allocation(edges, audit, budget_check)
        variable = [part for part in partition if part['status'] == 'VARIABLE']
        active.extend(variable)
        if variable:
            assert len({row['group'] for row in rows}) == 1
            groups.add(rows[0]['group'])
        result.append(dict(page=page, slots=rows, fixed=fixed, components=partition))
    support = dict(eligible=sum(map(len, pages.values())), empty=len(empty),
                   excluded_lines=len(excluded), variable=len(active), groups=len(groups),
                   variable_slots=sum(len(part['slots']) for part in active),
                   over_cap=sum(p['status'] == 'OVER_CAP' for row in result for p in row['components']),
                   passes=len(active) >= 12 and len(groups) >= 6)
    return dict(pages=result, empty=empty, excluded=excluded, support=support)


def effect(parts):
    distribution = Counter({0: 1})
    observed = 0
    for part in parts:
        observed += part['observed']
        extended = Counter()
        for x, n in distribution.items():
            for y, m in part['counts']:
                extended[x+y] += n*m
        distribution = extended
    total = sum(distribution.values())
    expected = Fraction(sum(score*n for score, n in distribution.items()), total)

    def likelihood(odds):
        lr = total*odds**observed/sum(n*odds**score for score, n in distribution.items())
        return dict(exact=str(lr), log2=log2(lr.numerator)-log2(lr.denominator))

    return dict(observed=observed, expected=rational(expected), excess=rational(observed-expected),
                upper=rational(Fraction(sum(n for k, n in distribution.items() if k >= observed), total)),
                lower=rational(Fraction(sum(n for k, n in distribution.items() if k <= observed), total)),
                switch_lr=likelihood(Fraction(2)), avoid_lr=likelihood(Fraction(1, 2)),
                distribution=[[score, n] for score, n in sorted(distribution.items())])


def analyze(results):
    if not all(value['support']['passes'] for value in results.values()):
        return 'UNASSESSABLE_MARGIN_SUPPORT', {}
    for value in results.values():
        value['effect'] = effect(p for row in value['pages'] for p in row['components'] if p['status'] == 'VARIABLE')
    keys = [(view, direction) for view in results for direction in ('upper', 'lower')]
    adjusted = dict(zip(keys, holm([Fraction(results[v]['effect'][d]['exact']) for v, d in keys])))
    for view, value in results.items():
        value['effect']['holm'] = {direction: rational(adjusted[view, direction]) for direction in ('upper', 'lower')}
    summaries = {view: {k: v for k, v in result['effect'].items() if k != 'distribution'}
                 for view, result in results.items()}
    for direction, favored, rival, name in (
        ('upper', 'switch_lr', 'avoid_lr', 'LOCAL_SWITCH_SUPPORTED'),
        ('lower', 'avoid_lr', 'switch_lr', 'LOCAL_AVOID_SUPPORTED'),
    ):
        if all(adjusted[view, direction] <= Fraction(1, 20)
               and Fraction(summary[favored]['exact']) > max(1, Fraction(summary[rival]['exact']))
               for view, summary in summaries.items()):
            return name, summaries
    return 'UNRESOLVED', summaries


def run(audit, read, write, budget, prior=None):
    results = {view: prepare(read(view), audit, budget) for view in base.VIEWS}
    outcome, summaries = analyze(results)
    for view, result in results.items():
        if prior is not None:
            base.near(result, prior(view), view)
        write(view, result)
    return dict(outcome=outcome, summaries=summaries,
                support={view: result['support'] for view, result in results.items()})


def main(audit):
    phase = 'auditor' if audit else 'producer'
    reg = base.load('data/metadata/E1248_registration.json')
    assert reg['sources'] == base.SOURCES and not reg['archives'][phase]
    assert reg['passes_per_file'] == dict(producer=1, auditor=1)
    for path, digest in reg['bindings'].items():
        assert path.startswith(('data/metadata/', 'tools/', 'experiments/', 'src/', 'logs/', 'tests/'))
        assert base.sha(path) == digest, path
    if audit:
        producer = base.load(f'{OUT}/producer_complete.json')
        assert producer['status'] == 'COMPLETE'
        for path, digest in producer['outputs'].items():
            assert path.startswith(f'{OUT}/producer/') and base.sha(path) == digest
    base.write(f'{OUT}/{phase}_started.json', dict(sources=reg['sources'], one_pass_each=True))
    start = time.monotonic()
    consumed, outputs = [], {}

    def budget():
        assert time.monotonic()-start < 300

    def read(view):
        path = f'results/E1165/v1/{view}/frame.json.gz'
        assert path in reg['sources'] and path not in consumed
        base.write(f'{OUT}/{phase}/{view}_source_started.json', dict(path=path, digest=reg['sources'][path]))
        consumed.append(path)
        frame = json.loads(opened.archive.read_once(path, reg['sources'][path]))
        base.validate_frame(frame, split, folds, base.ALPHABET)
        return frame

    def write(view, result):
        path = f'{OUT}/{phase}/{view}.json.gz'
        base.write(path, result, True)
        outputs[path] = base.sha(path)
        budget()
        assert (ROOT/path).stat().st_size <= 16*1024**2

    try:
        split = base.load('data/metadata/folio_split.json')
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        prior = (lambda view: base.readgz(f'{OUT}/producer/{view}.json.gz')) if audit else None
        result = run(audit, read, write, budget, prior)
        assert set(consumed) == set(reg['sources'])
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
    from tests.test_q_line_margin import fixture
    saved = {}
    inputs = fixture()
    produced = run(False, lambda _: inputs,
                   lambda view, result: saved.update({view: json.loads(json.dumps(result))}), lambda: None)
    audited = run(True, lambda _: inputs, lambda *_: None, lambda: None, saved.__getitem__)
    assert produced == audited and produced['outcome'] == 'LOCAL_SWITCH_SUPPORTED', produced
    print('Real entry point and invented producer/auditor JSON round trip passed')


if __name__ == '__main__':
    if '--fixture-check' in sys.argv:
        fixture_check()
    else:
        main('--audit' in sys.argv)
